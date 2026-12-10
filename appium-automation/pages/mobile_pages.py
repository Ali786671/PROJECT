from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class MobileAdvisorPage(BasePage):
    MENU_BTN = (By.ID, "menuToggleBtn")
    MENU_DRAWER = (By.ID, "collapsibleMenu")
    HERO_TITLE = (By.CSS_SELECTOR, ".hero h1")
    NAV_LOGIN_BTN = (By.ID, "navLoginBtn")
    NAV_USER_PROFILE = (By.ID, "navUserProfile")
    NAV_USER_NAME = (By.ID, "navUserName")
    REC_CROP = (By.ID, "recCropName")
    BTN_PREDICT = (By.ID, "btnPredict")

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
        self.wait_visible((By.ID, tab_id))


class MobileLoginPage(BasePage):
    TAB_LOGIN = (By.ID, "tabLoginBtn")
    TAB_REGISTER = (By.ID, "tabRegisterBtn")
    LOGIN_FORM = (By.ID, "loginForm")
    REGISTER_FORM = (By.ID, "registerForm")
    LOGIN_NAME = (By.ID, "loginName")
    LOGIN_EMAIL = (By.ID, "loginEmail")
    LOGIN_PASS = (By.ID, "loginPassword")
    REG_NAME = (By.ID, "regName")
    REG_EMAIL = (By.ID, "regEmail")
    REG_LOC = (By.ID, "regLocation")
    REG_PASS = (By.ID, "regPassword")
    BACK_LINK = (By.CSS_SELECTOR, ".back-link")

    def open_login(self):
        return self.open("login.html")
