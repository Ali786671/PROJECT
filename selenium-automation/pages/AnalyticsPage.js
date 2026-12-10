const { By } = require('selenium-webdriver');
const BasePage = require('./BasePage');

class AnalyticsPage extends BasePage {
  get locators() {
    return {
      tabPane: By.id('tab-analytics'),
      tableRows: By.css('#tab-analytics tbody tr'),
      probBars: By.css('#tab-analytics .prob-fill')
    };
  }
}

module.exports = AnalyticsPage;
