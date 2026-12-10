const fs = require('fs');
const path = require('path');
const config = require('../config/config');

fs.mkdirSync(config.screenshotsDir, { recursive: true });

async function captureScreenshot(driver, testId) {
  const safeId = String(testId).replace(/[^a-zA-Z0-9_-]/g, '_');
  const fileName = `${safeId}.png`;
  const fullPath = path.join(config.screenshotsDir, fileName);
  try {
    const b64 = await driver.takeScreenshot();
    fs.writeFileSync(fullPath, b64, 'base64');
    return path.relative(config.resultsDir, fullPath).replace(/\\/g, '/');
  } catch (err) {
    return '';
  }
}

module.exports = { captureScreenshot };
