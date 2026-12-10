const { By, until } = require('selenium-webdriver');
const config = require('../config/config');

class BasePage {
  constructor(driver) {
    this.driver = driver;
    this.timeout = config.explicitWaitMs;
  }

  async open(relativePath = '') {
    const target = `${config.baseUrl}${relativePath.replace(/^\/+/, '')}`;
    await this.driver.get(target);
    await this.waitForDocumentReady();
    return target;
  }

  async waitForDocumentReady() {
    await this.driver.wait(async () => {
      const state = await this.driver.executeScript('return document.readyState');
      return state === 'complete';
    }, this.timeout, 'Page did not finish loading');
  }

  async waitVisible(locator, timeout = this.timeout) {
    const el = await this.driver.wait(until.elementLocated(locator), timeout);
    await this.driver.wait(until.elementIsVisible(el), timeout);
    return el;
  }

  async find(locator) {
    return this.driver.findElement(locator);
  }

  async findAll(locator) {
    return this.driver.findElements(locator);
  }

  async clickSafe(locator) {
    const el = await this.waitVisible(locator);
    await this.driver.executeScript('arguments[0].scrollIntoView({block:"center"});', el);
    try {
      await el.click();
    } catch (_) {
      await this.driver.executeScript('arguments[0].click();', el);
    }
    return el;
  }

  async setInputValue(locator, value) {
    const el = await this.waitVisible(locator);
    await el.clear();
    await el.sendKeys(String(value));
    return el;
  }

  async getText(locator) {
    const el = await this.waitVisible(locator);
    return (await el.getText()).trim();
  }

  async isDisplayed(locator) {
    try {
      const els = await this.driver.findElements(locator);
      if (els.length === 0) return false;
      return await els[0].isDisplayed();
    } catch (_) {
      return false;
    }
  }

  async getTitle() {
    return this.driver.getTitle();
  }

  async setViewport(width, height) {
    await this.driver.manage().window().setRect({ width, height });
  }
}

module.exports = BasePage;
