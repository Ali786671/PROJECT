const { Builder } = require('selenium-webdriver');
const chrome = require('selenium-webdriver/chrome');
const logging = require('selenium-webdriver/lib/logging');
const config = require('../config/config');

async function createDriver() {
  const options = new chrome.Options();
  if (config.headless) {
    options.addArguments('--headless=new');
  }
  options.addArguments(
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--disable-gpu',
    '--window-size=1366,900',
    '--disable-extensions',
    '--disable-infobars'
  );

  const prefs = new logging.Preferences();
  prefs.setLevel(logging.Type.BROWSER, logging.Level.ALL);
  options.setLoggingPrefs(prefs);

  const driver = await new Builder()
    .forBrowser('chrome')
    .setChromeOptions(options)
    .build();

  await driver.manage().setTimeouts({
    implicit: 0,
    pageLoad: 30000,
    script: 15000
  });

  return driver;
}

async function getBrowserConsoleErrors(driver) {
  try {
    const logs = await driver.manage().logs().get(logging.Type.BROWSER);
    return logs
      .filter((entry) => entry.level && entry.level.name === 'SEVERE')
      .map((entry) => entry.message);
  } catch (err) {
    return [];
  }
}

module.exports = { createDriver, getBrowserConsoleErrors };
