import traceback
from utils.screenshot import capture_screenshot


class ResultListener:
    def __init__(self, logger):
        self.logger = logger
        self.results = []

    def record(self, tc, status, elapsed_ms, actual_result, failure_reason="", driver=None):
        screenshot_path = ""
        if status == "FAIL":
            if driver is not None:
                screenshot_path = capture_screenshot(driver, tc["testId"])
            self.logger.error(f"[FAIL] {tc['testId']} - {tc['testName']}: {failure_reason}")
        self.results.append({
            "testId": tc["testId"],
            "module": tc["module"],
            "testName": tc["testName"],
            "priority": tc["priority"],
            "status": status,
            "executionTimeMs": elapsed_ms,
            "preconditions": tc["preconditions"],
            "steps": tc["steps"],
            "testData": tc.get("testData", "N/A"),
            "expectedResult": tc["expectedResult"],
            "actualResult": actual_result,
            "failureReason": failure_reason,
            "screenshot": screenshot_path,
        })

    @staticmethod
    def format_exception(exc: Exception) -> str:
        tb = "".join(traceback.format_exception_only(type(exc), exc)).strip()
        return tb[:400]
