const { By } = require('selenium-webdriver');
const BasePage = require('./BasePage');

class LoginPage extends BasePage {
  get locators() {
    return {
      tabLoginBtn: By.id('tabLoginBtn'),
      tabRegisterBtn: By.id('tabRegisterBtn'),
      loginForm: By.id('loginForm'),
      registerForm: By.id('registerForm'),
      loginName: By.id('loginName'),
      loginEmail: By.id('loginEmail'),
      loginPassword: By.id('loginPassword'),
      btnSubmitLogin: By.id('btnSubmitLogin'),
      regName: By.id('regName'),
      regEmail: By.id('regEmail'),
      regLocation: By.id('regLocation'),
      regPassword: By.id('regPassword'),
      btnSubmitRegister: By.id('btnSubmitRegister'),
      btnDemoQuick: By.css('.btn-demo-quick'),
      authError: By.id('authError'),
      authSuccess: By.id('authSuccess'),
      backLink: By.css('.back-link')
    };
  }

  async openLogin() {
    return this.open('login.html');
  }
}

module.exports = LoginPage;
