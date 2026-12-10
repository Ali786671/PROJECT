from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class MobileAdvisorPage(BasePage):
    MENU_BTN = (By.CSS_SELECTOR, "#menuToggleBtn")
    MENU_DRAWER = (By.CSS_SELECTOR, "#collapsibleMenu")
    HERO_TITLE = (By.CSS_SELECTOR, ".hero h1")
    NAV_LOGIN_BTN = (By.CSS_SELECTOR, "#navLoginBtn")
    NAV_USER_PROFILE = (By.CSS_SELECTOR, "#navUserProfile")
    NAV_USER_NAME = (By.CSS_SELECTOR, "#navUserName")
    REC_CROP = (By.CSS_SELECTOR, "#recCropName")
    BTN_PREDICT = (By.CSS_SELECTOR, "#btnPredict")

    def open_home(self):
        return self.open("index.html")

    def open_menu(self):
        if not self.is_visible(self.MENU_DRAWER):
            self.click_safe(self.MENU_BTN)
            self.wait_visible(self.MENU_DRAWER)

    def close_menu(self):
        if self.is_visible(self.MENU_DRAWER):
            self.click_safe(self.MENU_BTN)

    def navigate_tab(self, tab_id: str):
        self.open_menu()
        self.click_safe((By.CSS_SELECTOR, f'button.nav-btn[data-tab="{tab_id}"]'))
        self.wait_visible((By.CSS_SELECTOR, f"#{tab_id}"))


class MobileLoginPage(BasePage):
    TAB_LOGIN = (By.CSS_SELECTOR, "#tabLoginBtn")
    TAB_REGISTER = (By.CSS_SELECTOR, "#tabRegisterBtn")
    LOGIN_FORM = (By.CSS_SELECTOR, "#loginForm")
    REGISTER_FORM = (By.CSS_SELECTOR, "#registerForm")
    LOGIN_NAME = (By.CSS_SELECTOR, "#loginName")
    LOGIN_EMAIL = (By.CSS_SELECTOR, "#loginEmail")
    LOGIN_PASS = (By.CSS_SELECTOR, "#loginPassword")
    REG_NAME = (By.CSS_SELECTOR, "#regName")
    REG_EMAIL = (By.CSS_SELECTOR, "#regEmail")
    REG_LOC = (By.CSS_SELECTOR, "#regLocation")
    REG_PASS = (By.CSS_SELECTOR, "#regPassword")
    BACK_LINK = (By.CSS_SELECTOR, ".back-link")

    def open_login(self):
        return self.open("login.html")
