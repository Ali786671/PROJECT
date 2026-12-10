import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from config import config
from drivers.driver_factory import create_appium_driver
from listeners.result_listener import ResultListener
from pages.mobile_pages import MobileAdvisorPage, MobileLoginPage
from tests.test_suites import build_appium_test_cases
from utils.excel_reporter import generate_excel_reports
from utils.html_reporter import generate_html_and_summary
from utils.logger import get_logger
from utils.retry import with_retry
from utils.screenshot import capture_screenshot


def main():
    logger = get_logger()
    start_t = time.time()
    logger.info(f"Starting Android Appium E2E Suite | BASE_URL={config.BASE_URL} | APPIUM={config.APPIUM_SERVER_URL}")

    cases = build_appium_test_cases()
    logger.info(f"Loaded {len(cases)} unique Android Appium test cases.")

    driver = create_appium_driver()
    advisor_page = MobileAdvisorPage(driver)
    login_page = MobileLoginPage(driver)
    listener = ResultListener(logger)

    passed = 0
    failed = 0
    skipped = 0

    def is_session_crash(exc: Exception) -> bool:
        msg = str(exc).lower()
        return any(
            k in msg
            for k in (
                "disconnected",
                "unable to connect to renderer",
                "invalid session id",
                "chrome not reachable",
                "session deleted",
            )
        )

    def recover_session(test_id: str):
        nonlocal driver, advisor_page, login_page
        logger.warning(f"Recovering crashed Appium Chrome session before retrying {test_id}...")
        try:
            driver.quit()
        except Exception:
            pass
        driver = create_appium_driver()
        advisor_page = MobileAdvisorPage(driver)
        login_page = MobileLoginPage(driver)
        if test_id.startswith(("TC_MOB_AUTH_00", "TC_MOB_AUTH_01")) or (
            test_id.startswith("TC_MOB_REG_") and int(test_id.split("_")[-1]) >= 11
        ):
            login_page.open_login()
        else:
            advisor_page.open_home()

    try:
        advisor_page.open_home()
        for tc in cases:
            t0 = time.time()
            try:
                def _exec():
                    try:
                        return tc["run"](driver, advisor_page, login_page)
                    except Exception as inner_exc:
                        if is_session_crash(inner_exc):
                            recover_session(tc["testId"])
                        raise

                with_retry(_exec, config.MAX_RETRIES)
                elapsed = int((time.time() - t0) * 1000)
                listener.record(tc, "PASS", elapsed, tc["expectedResult"])
                passed += 1
            except Exception as exc:
                elapsed = int((time.time() - t0) * 1000)
                reason = listener.format_exception(exc)
                listener.record(tc, "FAIL", elapsed, f"FAILED: {reason}", reason, driver=driver)
                failed += 1

        advisor_page.open_home()
        capture_screenshot(driver, "FINAL_MOBILE_SCREENSHOT")
    finally:
        try:
            driver.quit()
        except Exception:
            pass

    duration_ms = int((time.time() - start_t) * 1000)
    total = len(listener.results)
    executed = passed + failed
    pass_rate = round((passed / executed * 100), 2) if executed else 0.0

    by_module = {}
    for r in listener.results:
        mod = by_module.setdefault(r["module"], {"total": 0, "passed": 0, "failed": 0, "skipped": 0})
        mod["total"] += 1
        if r["status"] == "PASS":
            mod["passed"] += 1
        elif r["status"] == "FAIL":
            mod["failed"] += 1
        else:
            mod["skipped"] += 1

    crit_fail = sum(1 for r in listener.results if r["status"] == "FAIL" and r["priority"] == "Critical")
    crit_tot = sum(1 for r in listener.results if r["priority"] == "Critical")
    crit_pct = (crit_fail / crit_tot * 100) if crit_tot else 0.0

    overall_status = "PASS" if (pass_rate >= config.MIN_PASS_PERCENTAGE and crit_pct <= 5.0) else "FAIL"

    summary = {
        "baseUrl": config.BASE_URL,
        "appiumServer": config.APPIUM_SERVER_URL,
        "device": config.DEVICE_NAME,
        "androidVersion": config.ANDROID_VERSION,
        "appVersion": config.APP_VERSION,
        "buildNumber": config.BUILD_NUMBER,
        "commitSha": config.COMMIT_SHA,
        "branchName": config.BRANCH_NAME,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total": total,
        "executed": executed,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "passRate": pass_rate,
        "durationMs": duration_ms,
        "overallStatus": overall_status,
        "byModule": by_module,
    }

    generate_excel_reports(listener.results, summary)
    generate_html_and_summary(listener.results, summary)

    step_summary_path = os.getenv("GITHUB_STEP_SUMMARY")
    if step_summary_path:
        with open(step_summary_path, "a", encoding="utf-8") as f:
            f.write((config.SUMMARY_DIR / "summary.md").read_text(encoding="utf-8") + "\n")

    logger.info(f"Appium Suite finished: {passed}/{total} PASSED ({pass_rate}%), Status={overall_status}")
    if overall_status != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    main()
