from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from config import config


def normalize_locator(locator):
    by, val = locator
    if by == By.ID:
        return (By.CSS_SELECTOR, f"#{val}")
    return locator


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, config.EXPLICIT_WAIT_SEC)

    def open(self, path: str = "index.html"):
        url = f"{config.BASE_URL}{path.lstrip('/')}"
        self.driver.get(url)
        self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
        return url

    def wait_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(normalize_locator(locator)))

    def click_safe(self, locator):
        el = self.wait_visible(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        try:
            el.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", el)
        return el

    def set_value(self, locator, value):
        el = self.wait_visible(locator)
        el.clear()
        el.send_keys(str(value))
        return el

    def is_visible(self, locator) -> bool:
        try:
            els = self.driver.find_elements(*normalize_locator(locator))
            return len(els) > 0 and els[0].is_displayed()
        except Exception:
            return False

    def get_text(self, locator) -> str:
        return self.wait_visible(locator).text.strip()
