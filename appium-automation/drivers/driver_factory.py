import time
from appium import webdriver
from appium.options.android import UiAutomator2Options
from config import config


def create_appium_driver():
    options = UiAutomator2Options()
    options.platform_name = config.PLATFORM_NAME
    options.automation_name = "UiAutomator2"
    options.device_name = config.DEVICE_NAME
    options.set_capability("browserName", "Chrome")
    options.set_capability("autoGrantPermissions", True)
    options.set_capability("noReset", True)
    options.set_capability("newCommandTimeout", 300)
    options.set_capability(
        "goog:chromeOptions",
        {
            "args": [
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-fre",
                "--disable-notifications",
                "--ignore-certificate-errors",
            ]
        },
    )

    last_err = None
    for attempt in range(3):
        try:
            driver = webdriver.Remote(config.APPIUM_SERVER_URL, options=options)
            driver.implicitly_wait(0)
            return driver
        except Exception as err:
            last_err = err
            time.sleep(3)
    raise RuntimeError(f"Failed to start Appium Android Chrome session at {config.APPIUM_SERVER_URL}: {last_err}")
