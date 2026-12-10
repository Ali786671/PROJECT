const { By } = require('selenium-webdriver');
const BasePage = require('./BasePage');

class SettingsPage extends BasePage {
  get locators() {
    return {
      tabPane: By.id('tab-settings'),
      selects: By.css('#tab-settings select.form-control'),
      saveBtn: By.css('#tab-settings button.btn-primary')
    };
  }
}

module.exports = SettingsPage;
