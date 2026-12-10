import html
import json
from config import config


def generate_html_and_summary(results: list, summary: dict):
    config.HTML_DIR.mkdir(parents=True, exist_ok=True)
    config.JSON_DIR.mkdir(parents=True, exist_ok=True)
    config.SUMMARY_DIR.mkdir(parents=True, exist_ok=True)

    # JSON
    (config.JSON_DIR / "execution-results.json").write_text(
        json.dumps({"summary": summary, "results": results}, indent=2), encoding="utf-8"
    )

    passed = [r for r in results if r["status"] == "PASS"]
    failed = [r for r in results if r["status"] == "FAIL"]
    skipped = [r for r in results if r["status"] in ("SKIPPED", "BLOCKED")]

    passed_sample = "\n".join([f"✓ {r['testId']} - {r['testName']}" for r in passed[:20]])
    failed_sample = "\n".join([f"✗ {r['testId']} - {r['testName']}\nReason: {r['failureReason']}" for r in failed[:20]]) or "None"
    skipped_sample = "\n".join([f"- {r['testId']} ({r['testName']})" for r in skipped[:10]]) or "None"

    mod_table = "\n".join(
        f"| {mod} | {m['total']} | {m['passed']} | {m['failed']} | {(m['passed']/m['total']*100 if m['total'] else 0):.2f}% |"
        for mod, m in summary["byModule"].items()
    )

    md = f"""# Android Appium E2E Execution Summary

- **Build Number**: {summary['buildNumber']}
- **Execution Date**: {summary['timestamp']}
- **Git Commit**: {summary['commitSha']}
- **Branch**: {summary['branchName']}
- **App Version**: {summary['appVersion']}
- **Device**: {summary['device']}
- **Android Version**: {summary['androidVersion']}

## Execution Metrics
- **Total Test Cases**: {summary['total']}
- **Executed**: {summary['executed']}
- **Passed**: {summary['passed']}
- **Failed**: {summary['failed']}
- **Skipped**: {summary['skipped']}
- **Pass Percentage**: {summary['passRate']}%
- **Fail Percentage**: {100 - summary['passRate']:.2f}%
- **Execution Duration**: {summary['durationMs'] / 1000:.2f} s

## Module Pass Summary
| Module | Total | Passed | Failed | Pass Rate |
| :--- | ---: | ---: | ---: | ---: |
{mod_table}

## PASSED TESTS (Sample)
```
{passed_sample}
```

## FAILED TESTS
```
{failed_sample}
```

## SKIPPED TESTS
```
{skipped_sample}
```
"""
    (config.SUMMARY_DIR / "summary.md").write_text(md, encoding="utf-8")

    # HTML
    rows_html = []
    for r in results:
        bg, fg = ("#dcfce7", "#15803d") if r["status"] == "PASS" else ("#fee2e2", "#b91c1c")
        rows_html.append(
            f"<tr><td><code>{html.escape(r['testId'])}</code></td>"
            f"<td>{html.escape(r['module'])}</td>"
            f"<td>{html.escape(r['testName'])}</td>"
            f"<td>{html.escape(r['priority'])}</td>"
            f"<td><span style='padding:2px 8px;border-radius:10px;background:{bg};color:{fg};font-weight:700;'>{html.escape(r['status'])}</span></td>"
            f"<td>{r['executionTimeMs']} ms</td>"
            f"<td>{html.escape(r['actualResult'])}</td></tr>"
        )

    mod_bars = []
    for mod, m in summary["byModule"].items():
        pct = (m["passed"] / m["total"] * 100) if m["total"] else 0.0
        mod_bars.append(
            f"<div style='margin-bottom:8px;'><div style='display:flex;justify-content:space-between;font-size:13px;font-weight:600;'>"
            f"<span>{html.escape(mod)}</span><span>{m['passed']}/{m['total']} ({pct:.1f}%)</span></div>"
            f"<div style='height:9px;background:#e2e8f0;border-radius:5px;overflow:hidden;'>"
            f"<div style='width:{pct:.1f}%;background:#16a34a;height:100%;'></div></div></div>"
        )

    report_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Agro Android Appium E2E Report</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background:#f8fafc; color:#0f172a; margin:0; padding:24px; }}
    .wrap {{ max-width:1280px; margin:0 auto; }}
    .hero {{ background:linear-gradient(135deg,#1b5e20,#2e7d32); color:#fff; padding:24px; border-radius:14px; margin-bottom:20px; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin-bottom:20px; }}
    .card {{ background:#fff; border:1px solid #e2e8f0; border-radius:12px; padding:16px; }}
    .num {{ font-size:26px; font-weight:800; color:#1b5e20; }}
    .lbl {{ font-size:11px; text-transform:uppercase; color:#64748b; font-weight:700; }}
    table {{ width:100%; border-collapse:collapse; font-size:13px; }}
    th {{ background:#1b5e20; color:#fff; padding:10px; text-align:left; }}
    td {{ padding:8px 10px; border-bottom:1px solid #e2e8f0; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <h1 style="margin:0 0 6px 0;">📱 Agro Android Appium E2E Execution Report</h1>
      <div>Device: {html.escape(summary['device'])} (Android {html.escape(summary['androidVersion'])}) | App: {html.escape(summary['appVersion'])} | Build #{html.escape(summary['buildNumber'])}</div>
    </div>
    <div class="grid">
      <div class="card"><div class="num">{summary['total']}</div><div class="lbl">Total Tests</div></div>
      <div class="card"><div class="num" style="color:#15803d;">{summary['passed']}</div><div class="lbl">Passed</div></div>
      <div class="card"><div class="num" style="color:#b91c1c;">{summary['failed']}</div><div class="lbl">Failed</div></div>
      <div class="card"><div class="num" style="color:#b45309;">{summary['skipped']}</div><div class="lbl">Skipped</div></div>
      <div class="card"><div class="num">{summary['passRate']}%</div><div class="lbl">Pass Percentage</div></div>
      <div class="card"><div class="num">{summary['durationMs']/1000:.1f}s</div><div class="lbl">Duration</div></div>
    </div>
    <div class="card" style="margin-bottom:20px;">
      <h2 style="margin-top:0;">Module Breakdown</h2>
      {''.join(mod_bars)}
    </div>
    <div class="card">
      <h2 style="margin-top:0;">All Executed Mobile Test Cases ({len(results)})</h2>
      <table>
        <thead><tr><th>Test ID</th><th>Module</th><th>Test Name</th><th>Priority</th><th>Status</th><th>Time</th><th>Actual Result</th></tr></thead>
        <tbody>{''.join(rows_html)}</tbody>
      </table>
    </div>
  </div>
</body>
</html>"""

    (config.HTML_DIR / "execution-report.html").write_text(report_html, encoding="utf-8")
    (config.HTML_DIR / "dashboard.html").write_text(report_html, encoding="utf-8")
    (config.HTML_DIR / "trends.html").write_text(report_html, encoding="utf-8")
