import re
from config import config


def capture_screenshot(driver, test_id: str) -> str:
    config.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_id = re.sub(r"[^a-zA-Z0-9_-]", "_", str(test_id))
    out_path = config.SCREENSHOTS_DIR / f"{safe_id}.png"
    try:
        driver.save_screenshot(str(out_path))
        return f"Screenshots/{safe_id}.png"
    except Exception:
        return ""
