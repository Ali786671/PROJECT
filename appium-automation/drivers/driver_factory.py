import time
from appium import webdriver
from appium.options.android import UiAutomator2Options
from config import config


def create_appium_driver():
    options = UiAutomator2Options()
    options.platform_name = config.PLATFORM_NAME
    options.automation_name = "UiAutomator2"
    options.device_name = config.DEVICE_NAME
    options.browser_name = "Chrome"
    options.auto_grant_permissions = True
    options.no_reset = True
    options.new_command_timeout = 300
    options.set_capability(
        "goog:chromeOptions",
        {
            "args": [
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-fre",
                "--disable-notifications",
                "--ignore-certificate-errors",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--js-flags=--max-old-space-size=512",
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
            print(f"[Appium Driver] Attempt {attempt + 1}/3 failed: {err}", flush=True)
            time.sleep(3)
    raise RuntimeError(f"Failed to start Appium Android Chrome session at {config.APPIUM_SERVER_URL}: {last_err}")
