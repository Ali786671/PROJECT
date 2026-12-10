const fs = require('fs');
const path = require('path');
const ExcelJS = require('exceljs');
const config = require('../config/config');

function styleHeaderRow(row, bgColor = '1B5E20') {
  row.font = { bold: true, color: { argb: 'FFFFFFFF' }, size: 11 };
  row.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: `FF${bgColor}` } };
  row.alignment = { vertical: 'middle', horizontal: 'left', wrapText: true };
  row.height = 24;
}

function applyStatusStyle(cell, status) {
  const s = String(status).toUpperCase();
  if (s === 'PASS') {
    cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FFDCFCE7' } };
    cell.font = { bold: true, color: { argb: 'FF15803D' } };
  } else if (s === 'FAIL') {
    cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FFFEE2E2' } };
    cell.font = { bold: true, color: { argb: 'FFB91C1C' } };
  } else if (s === 'SKIPPED' || s === 'BLOCKED') {
    cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FFFEF3C7' } };
    cell.font = { bold: true, color: { argb: 'FF92400E' } };
  }
}

function populateTestSheet(ws, rows, includeStatusCol = true) {
  ws.views = [{ state: 'frozen', ySplit: 1 }];
  ws.columns = [
    { header: 'Test ID', key: 'testId', width: 18 },
    { header: 'Module', key: 'module', width: 22 },
    { header: 'Test Name', key: 'testName', width: 42 },
    { header: 'Priority', key: 'priority', width: 12 },
    { header: 'Status', key: 'status', width: 12 },
    { header: 'Execution Time', key: 'executionTime', width: 16 },
    { header: 'Preconditions', key: 'preconditions', width: 32 },
    { header: 'Test Steps', key: 'steps', width: 42 },
    { header: 'Test Data', key: 'testData', width: 28 },
    { header: 'Expected Result', key: 'expectedResult', width: 38 },
    { header: 'Actual Result', key: 'actualResult', width: 40 },
    { header: 'Failure Reason', key: 'failureReason', width: 32 },
    { header: 'Screenshot', key: 'screenshot', width: 28 }
  ];
  styleHeaderRow(ws.getRow(1));

  rows.forEach((r) => {
    const row = ws.addRow({
      testId: r.testId,
      module: r.module,
      testName: r.testName,
      priority: r.priority,
      status: r.status,
      executionTime: `${r.executionTimeMs} ms`,
      preconditions: r.preconditions,
      steps: r.steps,
      testData: r.testData || 'N/A',
      expectedResult: r.expectedResult,
      actualResult: r.actualResult,
      failureReason: r.failureReason || '',
      screenshot: r.screenshot || ''
    });
    if (includeStatusCol) {
      applyStatusStyle(row.getCell('status'), r.status);
    }
    row.alignment = { vertical: 'top', wrapText: true };
  });
}

async function generateExcelReports(results, summary) {
  fs.mkdirSync(config.excelDir, { recursive: true });

  const passed = results.filter((r) => r.status === 'PASS');
  const failed = results.filter((r) => r.status === 'FAIL');
  const skipped = results.filter((r) => r.status === 'SKIPPED' || r.status === 'BLOCKED');

  // 1. Master Workbook: Automation_Test_Report.xlsx (6 Sheets)
  const wb = new ExcelJS.Workbook();
  wb.creator = 'Agro QA Automation Framework';
  wb.created = new Date();

  const wsExecuted = wb.addWorksheet('Executed Test Cases');
  populateTestSheet(wsExecuted, results);

  const wsPassed = wb.addWorksheet('Passed Tests');
  populateTestSheet(wsPassed, passed);

  const wsFailed = wb.addWorksheet('Failed Tests');
  populateTestSheet(wsFailed, failed);

  const wsSkipped = wb.addWorksheet('Skipped Tests');
  populateTestSheet(wsSkipped, skipped);

  // Sheet 5: Execution Metrics
  const wsMetrics = wb.addWorksheet('Execution Metrics');
  wsMetrics.columns = [
    { header: 'Metric', key: 'metric', width: 32 },
    { header: 'Value', key: 'value', width: 48 }
  ];
  styleHeaderRow(wsMetrics.getRow(1));
  const metricEntries = [
    ['Target Live Deployment URL (BASE_URL)', summary.baseUrl],
    ['API Backend URL', summary.apiBaseUrl || 'Static GitHub Pages Mode'],
    ['Browser', `${summary.browser} (Headless: ${summary.headless})`],
    ['Build Number', summary.buildNumber],
    ['Commit SHA', summary.commitSha],
    ['Branch', summary.branchName],
    ['Execution Timestamp', summary.timestamp],
    ['Total Test Cases', summary.total],
    ['Executed', summary.executed],
    ['Passed', summary.passed],
    ['Failed', summary.failed],
    ['Skipped / Blocked', summary.skipped],
    ['Pass Percentage', `${summary.passRate}%`],
    ['Total Execution Duration', `${(summary.durationMs / 1000).toFixed(2)} s`],
    ['Deployment Readiness', summary.deploymentReadiness]
  ];
  metricEntries.forEach(([metric, value]) => wsMetrics.addRow({ metric, value }));

  // Module breakdown inside Execution Metrics
  wsMetrics.addRow({ metric: '', value: '' });
  const modHeader = wsMetrics.addRow({ metric: 'Module Breakdown', value: 'Passed / Total (Pass %)' });
  styleHeaderRow(modHeader, '2E7D32');
  Object.entries(summary.byModule).forEach(([mod, m]) => {
    const pct = m.total ? ((m.passed / m.total) * 100).toFixed(2) : '0.00';
    wsMetrics.addRow({ metric: mod, value: `${m.passed} / ${m.total} (${pct}%)` });
  });

  // Sheet 6: Defect Summary
  const wsDefects = wb.addWorksheet('Defect Summary');
  wsDefects.columns = [
    { header: 'Defect ID', key: 'defectId', width: 16 },
    { header: 'Test ID', key: 'testId', width: 18 },
    { header: 'Module', key: 'module', width: 22 },
    { header: 'Severity', key: 'severity', width: 14 },
    { header: 'Failure Reason', key: 'reason', width: 55 },
    { header: 'Screenshot', key: 'screenshot', width: 32 }
  ];
  styleHeaderRow(wsDefects.getRow(1), failed.length > 0 ? 'B91C1C' : '1B5E20');
  if (failed.length === 0) {
    wsDefects.addRow({
      defectId: 'NONE',
      testId: '-',
      module: 'All Modules',
      severity: 'None',
      reason: '0 defects detected across all executed live Selenium test cases.',
      screenshot: '-'
    });
  } else {
    failed.forEach((f, idx) => {
      wsDefects.addRow({
        defectId: `DEF_SEL_${String(idx + 1).padStart(3, '0')}`,
        testId: f.testId,
        module: f.module,
        severity: f.priority,
        reason: f.failureReason || f.actualResult,
        screenshot: f.screenshot || ''
      });
    });
  }

  const masterPath = path.join(config.excelDir, 'Automation_Test_Report.xlsx');
  await wb.xlsx.writeFile(masterPath);

  // 2. Passed_Test_Cases.xlsx
  const wbPass = new ExcelJS.Workbook();
  populateTestSheet(wbPass.addWorksheet('Passed Test Cases'), passed);
  await wbPass.xlsx.writeFile(path.join(config.excelDir, 'Passed_Test_Cases.xlsx'));

  // 3. Failed_Test_Cases.xlsx
  const wbFail = new ExcelJS.Workbook();
  populateTestSheet(wbFail.addWorksheet('Failed Test Cases'), failed);
  await wbFail.xlsx.writeFile(path.join(config.excelDir, 'Failed_Test_Cases.xlsx'));

  // 4. Summary_Report.xlsx
  const wbSum = new ExcelJS.Workbook();
  const wsSum = wbSum.addWorksheet('Summary');
  wsSum.columns = [
    { header: 'Metric', key: 'metric', width: 32 },
    { header: 'Value', key: 'value', width: 48 }
  ];
  styleHeaderRow(wsSum.getRow(1));
  metricEntries.forEach(([metric, value]) => wsSum.addRow({ metric, value }));
  await wbSum.xlsx.writeFile(path.join(config.excelDir, 'Summary_Report.xlsx'));

  return { masterPath };
}

module.exports = { generateExcelReports };
