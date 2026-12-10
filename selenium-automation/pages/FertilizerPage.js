const { By } = require('selenium-webdriver');
const BasePage = require('./BasePage');

class FertilizerPage extends BasePage {
  get locators() {
    return {
      tabPane: By.id('tab-fertilizer'),
      form: By.id('fertilizerForm'),
      crop: By.id('fert_crop'),
      area: By.id('fert_area'),
      unit: By.id('fert_unit'),
      n: By.id('fert_n'),
      p: By.id('fert_p'),
      k: By.id('fert_k'),
      submitBtn: By.css('#fertilizerForm button[type="submit"]'),
      resultsBox: By.id('fertResults'),
      doseSummary: By.id('doseFieldSummary'),
      doseUrea: By.id('doseUrea'),
      doseDap: By.id('doseDap'),
      doseMop: By.id('doseMop'),
      summaryText: By.id('fertSummaryText')
    };
  }

  async calculate(cropVal, areaVal, unitVal, nVal, pVal, kVal) {
    await this.driver.executeScript(
      `document.getElementById('fert_crop').value = arguments[0];
       document.getElementById('fert_unit').value = arguments[1];`,
      cropVal,
      unitVal
    );
    await this.setInputValue(this.locators.area, areaVal);
    await this.setInputValue(this.locators.n, nVal);
    await this.setInputValue(this.locators.p, pVal);
    await this.setInputValue(this.locators.k, kVal);
    await this.clickSafe(this.locators.submitBtn);
    await this.waitVisible(this.locators.resultsBox);
  }
}

module.exports = FertilizerPage;
