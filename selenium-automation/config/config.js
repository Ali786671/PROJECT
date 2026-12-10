const path = require('path');

function normalizeUrl(url) {
  if (!url) return '';
  return url.endsWith('/') ? url : `${url}/`;
}

const rawBaseUrl = process.env.BASE_URL || '';
if (!rawBaseUrl && process.env.REQUIRE_BASE_URL === 'true') {
  throw new Error('BASE_URL environment variable is required.');
}

const ROOT_DIR = path.resolve(__dirname, '..');
const RESULTS_DIR = path.join(ROOT_DIR, 'Test Results');

module.exports = {
  baseUrl: normalizeUrl(rawBaseUrl || 'https://Ali786671.github.io/PROJECT/'),
  apiBaseUrl: process.env.API_BASE_URL ? process.env.API_BASE_URL.replace(/\/+$/, '') : '',
  browser: process.env.BROWSER || 'chrome',
  headless: process.env.HEADLESS !== 'false',
  explicitWaitMs: Number(process.env.EXPLICIT_WAIT_MS || 12000),
  maxRetries: Number(process.env.TEST_RETRIES || 1),
  minPassPercentage: Number(process.env.MIN_PASS_PERCENTAGE || 95),
  rootDir: ROOT_DIR,
  resultsDir: RESULTS_DIR,
  excelDir: path.join(RESULTS_DIR, 'Excel'),
  htmlDir: path.join(RESULTS_DIR, 'HTML'),
  jsonDir: path.join(RESULTS_DIR, 'JSON'),
  screenshotsDir: path.join(RESULTS_DIR, 'Screenshots'),
  logsDir: path.join(RESULTS_DIR, 'Logs'),
  summaryDir: path.join(RESULTS_DIR, 'Summary'),
  historyDir: path.join(ROOT_DIR, 'reports', 'history'),
  buildNumber: process.env.GITHUB_RUN_NUMBER || 'local',
  commitSha: process.env.GITHUB_SHA || 'local',
  branchName: process.env.GITHUB_REF_NAME || 'main',
  repoSlug: process.env.GITHUB_REPOSITORY || 'Ali786671/PROJECT'
};
