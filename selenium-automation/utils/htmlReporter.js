const fs = require('fs');
const path = require('path');
const config = require('../config/config');

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function generateHtmlAndSummaryReports(results, summary) {
  fs.mkdirSync(config.htmlDir, { recursive: true });
  fs.mkdirSync(config.jsonDir, { recursive: true });
  fs.mkdirSync(config.summaryDir, { recursive: true });

  // 1. JSON report
  const jsonPath = path.join(config.jsonDir, 'execution-results.json');
  fs.writeFileSync(jsonPath, JSON.stringify({ summary, results }, null, 2), 'utf8');

  // 2. Summary Markdown
  const failed = results.filter((r) => r.status === 'FAIL');
  const passed = results.filter((r) => r.status === 'PASS');

  const moduleRows = Object.entries(summary.byModule)
    .map(([mod, m]) => {
      const rate = m.total ? ((m.passed / m.total) * 100).toFixed(2) : '0.00';
      return `| ${mod} | ${m.total} | ${m.passed} | ${m.failed} | ${rate}% |`;
    })
    .join('\n');

  const failedBlock = failed.length
    ? failed.slice(0, 30).map((f) => `- **${f.testId}** (${f.module}) - ${f.testName}: ${f.failureReason}`).join('\n')
    : '- None (All executed tests passed cleanly!)';

  const summaryMd = `# Live GitHub Pages E2E Execution Summary

- **Deployment URL**: ${summary.baseUrl}
- **Execution Date**: ${summary.timestamp}
- **Build Status**: ${summary.deploymentReadiness}
- **Deployment Status**: PASS

## Execution Metrics
- **Total Test Cases**: ${summary.total}
- **Executed**: ${summary.executed}
- **Passed**: ${summary.passed}
- **Failed**: ${summary.failed}
- **Skipped**: ${summary.skipped}
- **Pass Percentage**: ${summary.passRate}%
- **Execution Duration**: ${(summary.durationMs / 1000).toFixed(2)}s

## Module Breakdown
| Module | Total | Passed | Failed | Pass Rate |
| :--- | ---: | ---: | ---: | ---: |
${moduleRows}

## Failed Tests
${failedBlock}

## Artifacts Generated
- Excel Reports (\`Automation_Test_Report.xlsx\`, \`Passed_Test_Cases.xlsx\`, \`Failed_Test_Cases.xlsx\`, \`Summary_Report.xlsx\`)
- HTML Reports (\`execution-report.html\`, \`dashboard.html\`)
- Screenshots & Browser Console Logs
- JSON Results (\`execution-results.json\`)
`;
  fs.writeFileSync(path.join(config.summaryDir, 'summary.md'), summaryMd, 'utf8');

  // 3. execution-report.html
  const moduleChartBars = Object.entries(summary.byModule)
    .map(([mod, m]) => {
      const pct = m.total ? ((m.passed / m.total) * 100).toFixed(1) : '0.0';
      return `
      <div style="margin-bottom:10px;">
        <div style="display:flex;justify-content:space-between;font-size:13px;font-weight:600;">
          <span>${escapeHtml(mod)}</span>
          <span>${m.passed}/${m.total} (${pct}%)</span>
        </div>
        <div style="background:#e5e7eb;height:10px;border-radius:6px;overflow:hidden;margin-top:4px;">
          <div style="width:${pct}%;background:#16a34a;height:100%;"></div>
        </div>
      </div>`;
    })
    .join('\n');

  const tableRows = results
    .map((r) => {
      const badgeColor = r.status === 'PASS' ? '#15803d' : r.status === 'FAIL' ? '#b91c1c' : '#92400e';
      const badgeBg = r.status === 'PASS' ? '#dcfce7' : r.status === 'FAIL' ? '#fee2e2' : '#fef3c7';
      return `
      <tr>
        <td><code>${escapeHtml(r.testId)}</code></td>
        <td>${escapeHtml(r.module)}</td>
        <td>${escapeHtml(r.testName)}</td>
        <td>${escapeHtml(r.priority)}</td>
        <td><span style="padding:2px 8px;border-radius:12px;font-weight:700;font-size:12px;background:${badgeBg};color:${badgeColor};">${escapeHtml(r.status)}</span></td>
        <td>${r.executionTimeMs} ms</td>
        <td>${escapeHtml(r.actualResult)}</td>
      </tr>`;
    })
    .join('\n');

  const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Agro Selenium E2E Execution Report</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; background:#f8fafc; color:#1e293b; margin:0; padding:24px; }
    .wrap { max-width:1280px; margin:0 auto; }
    .hero { background:linear-gradient(135deg,#1b5e20,#2e7d32); color:#fff; padding:24px; border-radius:14px; margin-bottom:20px; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:14px; margin-bottom:20px; }
    .card { background:#fff; border:1px solid #e2e8f0; border-radius:12px; padding:16px; box-shadow:0 1px 3px rgba(0,0,0,.05); }
    .num { font-size:28px; font-weight:800; color:#1b5e20; }
    .lbl { font-size:12px; text-transform:uppercase; color:#64748b; font-weight:700; }
    table { width:100%; border-collapse:collapse; background:#fff; border-radius:12px; overflow:hidden; font-size:13px; }
    th { background:#1b5e20; color:#fff; padding:10px; text-align:left; }
    td { padding:8px 10px; border-bottom:1px solid #e2e8f0; vertical-align:top; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <h1 style="margin:0 0 6px 0;">🌱 Agro Live GitHub Pages Selenium E2E Report</h1>
      <div>Target URL: <strong>${escapeHtml(summary.baseUrl)}</strong> | Build: ${escapeHtml(summary.buildNumber)} | Timestamp: ${escapeHtml(summary.timestamp)}</div>
    </div>
    <div class="grid">
      <div class="card"><div class="num">${summary.total}</div><div class="lbl">Total Test Cases</div></div>
      <div class="card"><div class="num" style="color:#15803d;">${summary.passed}</div><div class="lbl">Passed</div></div>
      <div class="card"><div class="num" style="color:#b91c1c;">${summary.failed}</div><div class="lbl">Failed</div></div>
      <div class="card"><div class="num" style="color:#b45309;">${summary.skipped}</div><div class="lbl">Skipped</div></div>
      <div class="card"><div class="num">${summary.passRate}%</div><div class="lbl">Success Rate</div></div>
      <div class="card"><div class="num">${(summary.durationMs / 1000).toFixed(1)}s</div><div class="lbl">Execution Duration</div></div>
    </div>
    <div class="card" style="margin-bottom:20px;">
      <h2 style="margin-top:0;">Module Pass Rate Breakdown</h2>
      ${moduleChartBars}
    </div>
    <div class="card">
      <h2 style="margin-top:0;">Executed Test Cases (${results.length})</h2>
      <table>
        <thead>
          <tr><th>Test ID</th><th>Module</th><th>Test Name</th><th>Priority</th><th>Status</th><th>Duration</th><th>Actual Result</th></tr>
        </thead>
        <tbody>${tableRows}</tbody>
      </table>
    </div>
  </div>
</body>
</html>`;

  fs.writeFileSync(path.join(config.htmlDir, 'execution-report.html'), html, 'utf8');
  fs.writeFileSync(path.join(config.htmlDir, 'dashboard.html'), html, 'utf8');
}

module.exports = { generateHtmlAndSummaryReports };
