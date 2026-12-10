const { By } = require('selenium-webdriver');
const BasePage = require('./BasePage');

class AdvisorPage extends BasePage {
  get locators() {
    return {
      menuToggleBtn: By.id('menuToggleBtn'),
      collapsibleMenu: By.id('collapsibleMenu'),
      brandTitle: By.css('.brand-title'),
      brandSub: By.css('.brand-sub'),
      heroTitle: By.css('.hero h1'),
      heroDesc: By.css('.hero p'),
      navLoginBtn: By.id('navLoginBtn'),
      navUserProfile: By.id('navUserProfile'),
      navUserName: By.id('navUserName'),
      navGpsBadge: By.id('navGpsBadge'),
      navGpsText: By.id('navGpsText'),
      gpsRadarCanvas: By.id('gpsRadarCanvas'),
      telCoords: By.id('telCoords'),
      telAccuracy: By.id('telAccuracy'),
      telAltitude: By.id('telAltitude'),
      telZone: By.id('telZone'),
      locQuery: By.id('locQuery'),
      nVal: By.id('n_val'),
      pVal: By.id('p_val'),
      kVal: By.id('k_val'),
      phVal: By.id('ph_val'),
      tempVal: By.id('temp_val'),
      humidityVal: By.id('humidity_val'),
      rainfallVal: By.id('rainfall_val'),
      btnPredict: By.id('btnPredict'),
      recCropName: By.id('recCropName'),
      recConfidence: By.id('recConfidence'),
      recSeason: By.id('recSeason'),
      recWater: By.id('recWater'),
      recDuration: By.id('recDuration'),
      recSoil: By.id('recSoil'),
      btnPrint: By.css('.btn-print')
    };
  }

  async openHome() {
    return this.open('index.html');
  }

  async openMenu() {
    const visible = await this.isDisplayed(this.locators.collapsibleMenu);
    if (!visible) {
      await this.clickSafe(this.locators.menuToggleBtn);
      await this.waitVisible(this.locators.collapsibleMenu);
    }
  }

  async closeMenu() {
    const visible = await this.isDisplayed(this.locators.collapsibleMenu);
    if (visible) {
      await this.clickSafe(this.locators.menuToggleBtn);
    }
  }

  async navigateToTab(tabId) {
    await this.openMenu();
    await this.clickSafe(By.css(`button.nav-btn[data-tab="${tabId}"]`));
    await this.waitVisible(By.id(tabId));
  }

  async submitPrediction(values = {}) {
    if (values.N !== undefined) await this.setInputValue(this.locators.nVal, values.N);
    if (values.P !== undefined) await this.setInputValue(this.locators.pVal, values.P);
    if (values.K !== undefined) await this.setInputValue(this.locators.kVal, values.K);
    if (values.ph !== undefined) await this.setInputValue(this.locators.phVal, values.ph);
    if (values.temp !== undefined) await this.setInputValue(this.locators.tempVal, values.temp);
    if (values.humidity !== undefined) await this.setInputValue(this.locators.humidityVal, values.humidity);
    if (values.rain !== undefined) await this.setInputValue(this.locators.rainfallVal, values.rain);
    await this.clickSafe(this.locators.btnPredict);
    await this.driver.sleep(250);
  }
}

module.exports = AdvisorPage;
