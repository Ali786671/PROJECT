const fs = require('fs');
const path = require('path');
const config = require('../config/config');
const logger = require('../utils/logger');
const { createDriver, getBrowserConsoleErrors } = require('../drivers/driverFactory');
const { captureScreenshot } = require('../utils/screenshot');
const { withRetry } = require('../utils/retry');
const { generateExcelReports } = require('../utils/excelReporter');
const { generateHtmlAndSummaryReports } = require('../utils/htmlReporter');
const { runVerification } = require('./verifyDeployment');
const { getAllTestCases } = require('./testRegistry');

const AdvisorPage = require('../pages/AdvisorPage');
const DiseasePage = require('../pages/DiseasePage');
const CatalogPage = require('../pages/CatalogPage');
const FertilizerPage = require('../pages/FertilizerPage');
const AnalyticsPage = require('../pages/AnalyticsPage');
const SettingsPage = require('../pages/SettingsPage');
const LoginPage = require('../pages/LoginPage');

async function main() {
  const suiteStart = Date.now();
  logger.info(`Starting Selenium WebDriver E2E Suite | BASE_URL=${config.baseUrl}`);

  await runVerification();

  const cases = getAllTestCases();
  logger.info(`Loaded ${cases.length} unique Selenium test cases.`);

  const driver = await createDriver();
  const context = {
    driver,
    advisorPage: new AdvisorPage(driver),
    diseasePage: new DiseasePage(driver),
    catalogPage: new CatalogPage(driver),
    fertilizerPage: new FertilizerPage(driver),
    analyticsPage: new AnalyticsPage(driver),
    settingsPage: new SettingsPage(driver),
    loginPage: new LoginPage(driver)
  };

  const results = [];
  let passed = 0;
  let failed = 0;
  let skipped = 0;

  try {
    await context.advisorPage.openHome();

    for (const tc of cases) {
      const t0 = Date.now();
      let status = 'PASS';
      let actualResult = tc.expectedResult;
      let failureReason = '';
      let screenshot = '';

      try {
        await withRetry(() => tc.run(context), config.maxRetries);
        passed++;
      } catch (err) {
        status = 'FAIL';
        failed++;
        failureReason = err && err.message ? err.message : String(err);
        actualResult = `FAILED: ${failureReason}`;
        screenshot = await captureScreenshot(driver, tc.testId);
        const consoleErrs = await getBrowserConsoleErrors(driver);
        logger.error(`[FAIL] ${tc.testId} (${tc.testName}): ${failureReason}${consoleErrs.length ? ' | Console: ' + consoleErrs.join('; ') : ''}`);
      }

      results.push({
        testId: tc.testId,
        module: tc.module,
        testName: tc.testName,
        priority: tc.priority,
        status,
        executionTimeMs: Date.now() - t0,
        preconditions: tc.preconditions,
        steps: tc.steps,
        testData: tc.testData,
        expectedResult: tc.expectedResult,
        actualResult,
        failureReason,
        screenshot
      });
    }

    // Capture verification milestone screenshot
    await context.advisorPage.openHome();
    await captureScreenshot(driver, 'FINAL_LIVE_DEPLOYMENT');
  } finally {
    await driver.quit();
  }

  const durationMs = Date.now() - suiteStart;
  const total = results.length;
  const executed = passed + failed;
  const passRate = executed ? Number(((passed / executed) * 100).toFixed(2)) : 0;

  const byModule = {};
  for (const r of results) {
    if (!byModule[r.module]) byModule[r.module] = { total: 0, passed: 0, failed: 0, skipped: 0 };
    byModule[r.module].total++;
    if (r.status === 'PASS') byModule[r.module].passed++;
    else if (r.status === 'FAIL') byModule[r.module].failed++;
    else byModule[r.module].skipped++;
  }

  const criticalFailures = results.filter((r) => r.status === 'FAIL' && r.priority === 'Critical').length;
  const criticalTotal = results.filter((r) => r.priority === 'Critical').length;
  const criticalFailPct = criticalTotal ? (criticalFailures / criticalTotal) * 100 : 0;

  const deploymentReadiness = passRate >= config.minPassPercentage && criticalFailPct <= 5 ? 'PASS' : 'FAIL';

  const summary = {
    baseUrl: config.baseUrl,
    apiBaseUrl: config.apiBaseUrl,
    browser: config.browser,
    headless: config.headless,
    buildNumber: config.buildNumber,
    commitSha: config.commitSha,
    branchName: config.branchName,
    timestamp: new Date().toISOString(),
    total,
    executed,
    passed,
    failed,
    skipped,
    passRate,
    durationMs,
    criticalFailures,
    criticalFailPct: Number(criticalFailPct.toFixed(2)),
    deploymentReadiness,
    byModule
  };

  await generateExcelReports(results, summary);
  generateHtmlAndSummaryReports(results, summary);

  // Append step summary in GitHub Actions if configured
  if (process.env.GITHUB_STEP_SUMMARY) {
    const md = fs.readFileSync(path.join(config.summaryDir, 'summary.md'), 'utf8');
    fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, md + '\n', 'utf8');
  }

  logger.info(`Suite completed: ${passed}/${total} PASSED (${passRate}%), ${failed} FAILED, Status=${deploymentReadiness}`);

  if (deploymentReadiness !== 'PASS') {
    process.exit(1);
  }
}

main().catch((err) => {
  logger.error(`Fatal Selenium suite error: ${err.stack || err.message}`);
  process.exit(1);
});
