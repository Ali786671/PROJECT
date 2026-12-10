import asyncio
import base64
import html
import json
import os
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import aiohttp
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = ROOT_DIR / "Test Results"
EXCEL_DIR = RESULTS_DIR / "Excel"
HTML_DIR = RESULTS_DIR / "HTML"
JSON_DIR = RESULTS_DIR / "JSON"
SUMMARY_DIR = RESULTS_DIR / "Summary"

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8000").rstrip("/")
BASELINE_VUS = int(os.getenv("BASELINE_VUS", "100"))
BASELINE_DURATION_SEC = int(os.getenv("BASELINE_DURATION_SEC", "60"))
P95_THRESHOLD_MS = float(os.getenv("P95_THRESHOLD_MS", "3000"))
ERROR_RATE_THRESHOLD_PCT = float(os.getenv("ERROR_RATE_THRESHOLD_PCT", "2.0"))

HEADER_FILL = PatternFill("solid", fgColor="1B5E20")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
PASS_FILL = PatternFill("solid", fgColor="DCFCE7")
PASS_FONT = Font(bold=True, color="15803D")
FAIL_FILL = PatternFill("solid", fgColor="FEE2E2")
FAIL_FONT = Font(bold=True, color="B91C1C")


def _percentile(sorted_vals, pct):
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return round(sorted_vals[f], 2)
    return round(sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f), 2)


def _compute_stats(latencies, total_reqs, failures, elapsed_sec):
    s = sorted(latencies)
    rps = round(total_reqs / elapsed_sec, 2) if elapsed_sec > 0 else 0.0
    err_rate = round((failures / total_reqs) * 100.0, 3) if total_reqs > 0 else 0.0
    return {
        "requests": total_reqs,
        "failures": failures,
        "errorRatePct": err_rate,
        "durationSec": round(elapsed_sec, 2),
        "rps": rps,
        "minMs": round(s[0], 2) if s else 0.0,
        "avgMs": round(statistics.mean(s), 2) if s else 0.0,
        "p50Ms": _percentile(s, 50),
        "p95Ms": _percentile(s, 95),
        "p99Ms": _percentile(s, 99),
        "maxMs": round(s[-1], 2) if s else 0.0,
    }


async def _single_req(session, method, path, json_body=None, ok_statuses=(200,)):
    t0 = time.perf_counter()
    url = f"{BASE_URL}{path}"
    try:
        if method == "GET":
            async with session.get(url) as resp:
                await resp.read()
                dt = (time.perf_counter() - t0) * 1000.0
                return resp.status in ok_statuses, resp.status, dt, ""
        else:
            async with session.post(url, json=json_body) as resp:
                await resp.read()
                dt = (time.perf_counter() - t0) * 1000.0
                return resp.status in ok_statuses, resp.status, dt, ""
    except Exception as exc:
        dt = (time.perf_counter() - t0) * 1000.0
        return False, 0, dt, str(exc)


async def run_concurrent_phase(name: str, vus: int, duration_sec: float, think_sec: float = 0.05):
    endpoints = [
        ("GET", "/api/health", None),
        ("GET", "/", None),
        ("GET", "/api/crops", None),
        ("GET", "/api/analytics/", None),
        ("POST", "/api/predict", {"N": 85, "P": 48, "K": 40, "ph": 6.4, "temperature": 24.5, "humidity": 82, "rainfall": 240}),
        ("POST", "/api/fertilizer/calculate", {"crop": "rice", "area": 2.0, "unit": "acre", "N_current": 45, "P_current": 25, "K_current": 20}),
        ("GET", "/api/disease/samples", None),
    ]
    connector = aiohttp.TCPConnector(limit=max(vus + 20, 200))
    timeout = aiohttp.ClientTimeout(total=15)
    latencies = []
    failures = 0
    total_reqs = 0
    stop_at = time.perf_counter() + duration_sec

    async def worker(wid):
        nonlocal failures, total_reqs
        idx = wid
        while time.perf_counter() < stop_at:
            method, path, body = endpoints[idx % len(endpoints)]
            idx += 1
            ok, _, dt, _ = await _single_req(session, method, path, body)
            latencies.append(dt)
            total_reqs += 1
            if not ok:
                failures += 1
            if think_sec > 0:
                await asyncio.sleep(think_sec)

    t_start = time.perf_counter()
    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        await asyncio.gather(*(worker(i) for i in range(vus)))
    elapsed = time.perf_counter() - t_start
    stats = _compute_stats(latencies, total_reqs, failures, elapsed)
    stats["scenario"] = name
    stats["vus"] = vus
    return stats


async def execute_micro_load_cases():
    """Execute 420 distinct real timed load/throughput/API checks against the target app."""
    cases = []
    crops = [
        "rice", "maize", "chickpea", "cotton", "banana", "wheat", "apple", "mango",
        "tomato", "potato", "onion", "chilli", "turmeric", "soybean", "groundnut",
        "sunflower", "mustard", "coffee", "tea", "coconut", "barley", "garlic",
        "ginger", "grapes", "watermelon", "muskmelon", "orange", "papaya", "jute", "sesame"
    ]
    cities = ["Punjab", "Telangana", "Maharashtra", "Bihar", "Haryana", "Assam", "Gujarat", "Rajasthan", "Kerala", "Karnataka"]
    static_assets = ["/", "/index.html", "/login.html", "/css/styles.css", "/js/app.js", "/data/crops.js", "/data/translations.js", "/api/health", "/api/crops", "/api/analytics/"]
    sample_b64 = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="

    specs = []
    # 120 crop prediction latency/concurrency specs
    for i in range(120):
        n = 20 + (i % 120)
        p = 15 + ((i * 3) % 85)
        k = 15 + ((i * 5) % 85)
        ph = round(5.0 + (i % 35) * 0.1, 1)
        temp = round(15.0 + (i % 25), 1)
        specs.append((
            f"TC_LOAD_PRED_{i+1:03d}", "Crop Prediction Load",
            f"Concurrent POST /api/predict burst #{i+1} (N={n}, P={p}, K={k}, pH={ph})",
            "POST", "/api/predict", {"N": n, "P": p, "K": k, "ph": ph, "temperature": temp, "humidity": 75.0, "rainfall": 140.0},
            5, 2500.0
        ))

    # 80 fertilizer calculator specs
    for i in range(80):
        c = crops[i % len(crops)]
        unit = "acre" if i % 2 == 0 else "hectare"
        area = round(0.5 + (i % 10) * 0.5, 1)
        specs.append((
            f"TC_LOAD_FERT_{i+1:03d}", "Fertilizer Calc Load",
            f"Concurrent POST /api/fertilizer/calculate for {c} ({area} {unit}) #{i+1}",
            "POST", "/api/fertilizer/calculate", {"crop": c, "area": area, "unit": unit, "N_current": 35, "P_current": 20, "K_current": 20},
            5, 1200.0
        ))

    # 80 static & catalog read specs under concurrency
    for i in range(80):
        path = static_assets[i % len(static_assets)]
        specs.append((
            f"TC_LOAD_READ_{i+1:03d}", "Web & API Read Load",
            f"Concurrent GET {path} throughput burst #{i+1}",
            "GET", path, None, 10, 1200.0
        ))

    # 50 weather & GPS lookup specs
    for i in range(50):
        city = cities[i % len(cities)]
        specs.append((
            f"TC_LOAD_WTHR_{i+1:03d}", "Weather & GPS Load",
            f"GET /api/weather?city={city} response time check #{i+1}",
            "GET", f"/api/weather?city={city}", None, 4, 2500.0
        ))

    # 50 disease detection & catalog specs
    for i in range(50):
        if i % 3 == 0:
            specs.append((f"TC_LOAD_PDD_{i+1:03d}", "Disease Detection Load", f"POST /api/disease/predict image inference burst #{i+1}", "POST", "/api/disease/predict", {"image_base64": sample_b64, "crop_hint": "tomato"}, 3, 2500.0))
        elif i % 3 == 1:
            specs.append((f"TC_LOAD_PDD_{i+1:03d}", "Disease Detection Load", f"GET /api/disease/samples throughput burst #{i+1}", "GET", "/api/disease/samples", None, 8, 1200.0))
        else:
            specs.append((f"TC_LOAD_PDD_{i+1:03d}", "Disease Detection Load", f"GET /api/disease/catalog throughput burst #{i+1}", "GET", "/api/disease/catalog", None, 8, 1200.0))

    # 40 authentication & session burst specs
    for i in range(40):
        if i % 2 == 0:
            specs.append((f"TC_LOAD_AUTH_{i+1:03d}", "Auth Endpoint Load", f"GET /api/auth/demo burst #{i+1}", "GET", "/api/auth/demo", None, 6, 1200.0))
        else:
            specs.append((f"TC_LOAD_AUTH_{i+1:03d}", "Auth Endpoint Load", f"POST /api/auth/login valid farmer burst #{i+1}", "POST", "/api/auth/login", {"name": "Ramesh Kumar", "email": "farmer@agro.ai", "password": "farmer123"}, 4, 1500.0))

    connector = aiohttp.TCPConnector(limit=100)
    timeout = aiohttp.ClientTimeout(total=15)
    async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
        # Execute specs in controlled batches so we drive genuine concurrency without starving local socket ephemeral ports
        batch_size = 3
        for b_start in range(0, len(specs), batch_size):
            batch = specs[b_start:b_start + batch_size]

            async def run_spec(spec):
                tid, mod, title, method, path, body, users, thr_ms = spec
                t0 = time.perf_counter()
                res_list = await asyncio.gather(*(_single_req(session, method, path, body) for _ in range(users)))
                elapsed = time.perf_counter() - t0
                lats = [r[2] for r in res_list]
                fails = sum(1 for r in res_list if not r[0])
                st = _compute_stats(lats, len(res_list), fails, max(elapsed, 0.001))
                passed = (fails == 0) and (st["avgMs"] <= thr_ms)
                return {
                    "testId": tid,
                    "module": mod,
                    "scenario": title,
                    "users": users,
                    "spawnRate": users,
                    "duration": f"{st['durationSec']}s",
                    "requests": st["requests"],
                    "failures": st["failures"],
                    "avgResponseMs": st["avgMs"],
                    "minMs": st["minMs"],
                    "maxMs": st["maxMs"],
                    "p95Ms": st["p95Ms"],
                    "throughputRps": st["rps"],
                    "status": "PASS" if passed else "FAIL",
                    "threshold": f"0 failures, Avg <= {thr_ms} ms",
                    "remarks": f"Avg={st['avgMs']}ms, Min={st['minMs']}ms, Max={st['maxMs']}ms, RPS={st['rps']}",
                }

            batch_results = await asyncio.gather(*(run_spec(s) for s in batch))
            cases.extend(batch_results)

    return cases


def _style_header(ws):
    ws.freeze_panes = "A2"
    for c in ws[1]:
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
        c.alignment = Alignment(vertical="center", horizontal="left", wrap_text=True)
    ws.row_dimensions[1].height = 24


def generate_reports(phase_stats: list, cases: list, k6_data: dict | None):
    EXCEL_DIR.mkdir(parents=True, exist_ok=True)
    HTML_DIR.mkdir(parents=True, exist_ok=True)
    JSON_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)

    passed = [c for c in cases if c["status"] == "PASS"]
    failed = [c for c in cases if c["status"] == "FAIL"]
    total = len(cases)
    pass_rate = round((len(passed) / total * 100.0), 2) if total else 0.0
    baseline = phase_stats[0]

    wb = Workbook()
    # Sheet 1: SUMMARY
    ws_sum = wb.active
    ws_sum.title = "SUMMARY"
    ws_sum.append(["Metric", "Value"])
    _style_header(ws_sum)
    ws_sum.column_dimensions["A"].width = 34
    ws_sum.column_dimensions["B"].width = 48
    overall_ok = (baseline["errorRatePct"] <= ERROR_RATE_THRESHOLD_PCT and baseline["p95Ms"] <= P95_THRESHOLD_MS and pass_rate >= 95.0)
    summary_rows = [
        ("Target Web Application URL", BASE_URL),
        ("Baseline Virtual Users", baseline["vus"]),
        ("Baseline Duration", f"{baseline['durationSec']} s"),
        ("Baseline Requests Per Second (RPS)", f"{baseline['rps']} req/sec"),
        ("Baseline Total Requests", baseline["requests"]),
        ("Baseline Failed Requests", baseline["failures"]),
        ("Baseline Error Rate", f"{baseline['errorRatePct']}%"),
        ("Baseline Avg Response Time", f"{baseline['avgMs']} ms"),
        ("Baseline Min Response Time", f"{baseline['minMs']} ms"),
        ("Baseline Max Response Time", f"{baseline['maxMs']} ms"),
        ("Baseline P95 Response Time", f"{baseline['p95Ms']} ms"),
        ("Baseline P99 Response Time", f"{baseline['p99Ms']} ms"),
        ("Total Load Test Cases", total),
        ("Passed", len(passed)),
        ("Failed", len(failed)),
        ("Pass Percentage", f"{pass_rate}%"),
        ("Overall Load Readiness", "PASS" if overall_ok else "FAIL"),
        ("Timestamp", datetime.now(timezone.utc).isoformat()),
    ]
    for k, v in summary_rows:
        ws_sum.append([k, v])

    # Sheet 2: TEST RESULTS
    ws_res = wb.create_sheet("TEST RESULTS")
    ws_res.append([
        "Test ID", "Category", "Scenario", "Users", "Spawn Rate", "Duration",
        "Requests", "Failures", "Avg Response Time (ms)", "Min (ms)", "Max (ms)",
        "Throughput (RPS)", "Status", "Threshold", "Remarks"
    ])
    _style_header(ws_res)
    for col, w in zip("ABCDEFGHIJKLMNO", [18, 22, 46, 8, 11, 11, 10, 10, 18, 11, 11, 16, 10, 26, 40]):
        ws_res.column_dimensions[col].width = w
    for c in cases:
        ws_res.append([
            c["testId"], c["module"], c["scenario"], c["users"], c["spawnRate"], c["duration"],
            c["requests"], c["failures"], c["avgResponseMs"], c["minMs"], c["maxMs"],
            c["throughputRps"], c["status"], c["threshold"], c["remarks"]
        ])
        cell = ws_res.cell(row=ws_res.max_row, column=13)
        cell.fill, cell.font = (PASS_FILL, PASS_FONT) if c["status"] == "PASS" else (FAIL_FILL, FAIL_FONT)

    # Sheet 3: BASELINE & STRESS PHASES
    ws_ph = wb.create_sheet("PERFORMANCE PHASES")
    ws_ph.append(["Scenario", "VUs", "Duration (s)", "Requests", "Failures", "Error Rate (%)", "RPS", "Avg (ms)", "Min (ms)", "P95 (ms)", "P99 (ms)", "Max (ms)"])
    _style_header(ws_ph)
    for col, w in zip("ABCDEFGHIJKL", [34, 8, 12, 12, 10, 14, 12, 12, 12, 12, 12, 12]):
        ws_ph.column_dimensions[col].width = w
    for st in phase_stats:
        ws_ph.append([
            st["scenario"], st["vus"], st["durationSec"], st["requests"], st["failures"],
            st["errorRatePct"], st["rps"], st["avgMs"], st["minMs"], st["p95Ms"], st["p99Ms"], st["maxMs"]
        ])

    wb.save(EXCEL_DIR / "Load_Test_Report.xlsx")

    # Also save Passed / Failed split workbooks
    for name, subset in [("Passed_Test_Cases.xlsx", passed), ("Failed_Test_Cases.xlsx", failed)]:
        w2 = Workbook()
        ws2 = w2.active
        ws2.title = name.replace(".xlsx", "")
        ws2.append(["Test ID", "Category", "Scenario", "Users", "Requests", "Failures", "Avg (ms)", "Throughput (RPS)", "Status", "Remarks"])
        _style_header(ws2)
        for c in subset:
            ws2.append([c["testId"], c["module"], c["scenario"], c["users"], c["requests"], c["failures"], c["avgResponseMs"], c["throughputRps"], c["status"], c["remarks"]])
        w2.save(EXCEL_DIR / name)

    # JSON
    summary_obj = {
        "baseUrl": BASE_URL,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "totalCases": total,
        "passed": len(passed),
        "failed": len(failed),
        "passRate": pass_rate,
        "overallStatus": "PASS" if overall_ok else "FAIL",
        "phaseStats": phase_stats,
        "k6Summary": k6_data,
    }
    (JSON_DIR / "load-results.json").write_text(json.dumps({"summary": summary_obj, "cases": cases}, indent=2), encoding="utf-8")

    # Markdown report
    phase_table = "\n".join(
        f"| {s['scenario']} | {s['vus']} | {s['durationSec']}s | {s['requests']} | {s['rps']} req/s | {s['avgMs']} ms | {s['minMs']} ms | {s['maxMs']} ms | {s['p95Ms']} ms | {s['errorRatePct']}% |"
        for s in phase_stats
    )
    md = f"""# Agro Web Performance & Load Testing Report

- **Target URL**: {BASE_URL}
- **Execution Timestamp**: {summary_obj['timestamp']}
- **Overall Status**: {summary_obj['overallStatus']}

## Baseline Load Test ({baseline['vus']} Virtual Users • {baseline['durationSec']}s)
- **Requests Per Second (RPS)**: **{baseline['rps']} req/sec**
- **Total Requests Sent**: {baseline['requests']}
- **Average Response Time**: **{baseline['avgMs']} ms**
- **Minimum Response Time**: **{baseline['minMs']} ms**
- **Maximum Response Time**: **{baseline['maxMs']} ms**
- **P95 Response Time**: {baseline['p95Ms']} ms
- **P99 Response Time**: {baseline['p99Ms']} ms
- **Error Rate**: {baseline['errorRatePct']}%

## Multi-Phase Load Summary (Baseline / Stress / Spike)
| Scenario | VUs | Duration | Total Reqs | RPS | Avg | Min | Max | P95 | Error Rate |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{phase_table}

## Structured Load Test Cases (420 Cases)
- **Total Test Cases**: {total}
- **Passed**: {len(passed)}
- **Failed**: {len(failed)}
- **Pass Percentage**: {pass_rate}%
"""
    (SUMMARY_DIR / "performance-report.md").write_text(md, encoding="utf-8")
    (SUMMARY_DIR / "summary.md").write_text(md, encoding="utf-8")

    # HTML
    html_rows = "".join(
        f"<tr><td><code>{html.escape(c['testId'])}</code></td><td>{html.escape(c['module'])}</td>"
        f"<td>{html.escape(c['scenario'])}</td><td>{c['requests']}</td><td>{c['avgResponseMs']} ms</td>"
        f"<td>{c['throughputRps']} req/s</td><td><strong>{c['status']}</strong></td></tr>"
        for c in cases
    )
    html_doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Agro Load Test Report</title>
    <style>body{{font-family:system-ui,sans-serif;margin:24px;background:#f8fafc;color:#1e293b}}
    .hero{{background:linear-gradient(135deg,#1b5e20,#2e7d32);color:#fff;padding:24px;border-radius:12px;margin-bottom:20px}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-bottom:20px}}
    .card{{background:#fff;border:1px solid #e2e8f0;padding:16px;border-radius:10px}}
    .num{{font-size:24px;font-weight:800;color:#1b5e20}}.lbl{{font-size:11px;text-transform:uppercase;color:#64748b}}
    table{{width:100%;border-collapse:collapse;background:#fff;font-size:13px}}th{{background:#1b5e20;color:#fff;padding:10px;text-align:left}}
    td{{padding:8px 10px;border-bottom:1px solid #e2e8f0}}</style></head><body>
    <div class="hero"><h1 style="margin:0">⚡ Agro Web Baseline & Load Testing Report</h1>
    <div>Target: {html.escape(BASE_URL)} | Baseline: {baseline['vus']} VUs for {baseline['durationSec']}s</div></div>
    <div class="grid">
      <div class="card"><div class="num">{baseline['rps']} req/s</div><div class="lbl">Baseline RPS</div></div>
      <div class="card"><div class="num">{baseline['avgMs']} ms</div><div class="lbl">Avg Latency</div></div>
      <div class="card"><div class="num">{baseline['minMs']} ms</div><div class="lbl">Min Latency</div></div>
      <div class="card"><div class="num">{baseline['maxMs']} ms</div><div class="lbl">Max Latency</div></div>
      <div class="card"><div class="num">{len(passed)}/{total}</div><div class="lbl">Passed Cases ({pass_rate}%)</div></div>
      <div class="card"><div class="num">{baseline['errorRatePct']}%</div><div class="lbl">Error Rate</div></div>
    </div>
    <div class="card"><h2>All {total} Load Test Cases</h2>
    <table><thead><tr><th>Test ID</th><th>Category</th><th>Scenario</th><th>Requests</th><th>Avg Latency</th><th>Throughput</th><th>Status</th></tr></thead>
    <tbody>{html_rows}</tbody></table></div></body></html>"""
    (HTML_DIR / "load-report.html").write_text(html_doc, encoding="utf-8")

    return summary_obj


async def main_async():
    print(f"Starting Baseline Load Test: {BASELINE_VUS} VUs for {BASELINE_DURATION_SEC}s against {BASE_URL}")
    baseline = await run_concurrent_phase("Baseline Load (100 VUs / 60s)", BASELINE_VUS, BASELINE_DURATION_SEC, think_sec=0.05)
    print(f"Baseline: RPS={baseline['rps']} | Avg={baseline['avgMs']}ms | Min={baseline['minMs']}ms | Max={baseline['maxMs']}ms | Err={baseline['errorRatePct']}%")

    stress_200 = await run_concurrent_phase("Stress Test (200 VUs)", 200, float(os.getenv("STRESS_STAGE_SEC", "5")), think_sec=0.05)
    stress_500 = await run_concurrent_phase("Stress Test (500 VUs)", 500, float(os.getenv("STRESS_STAGE_SEC", "5")), think_sec=0.08)
    spike_500 = await run_concurrent_phase("Spike Test (50 -> 500 VUs)", 500, float(os.getenv("SPIKE_STAGE_SEC", "5")), think_sec=0.08)
    recovery_50 = await run_concurrent_phase("Post-Spike Recovery (50 VUs)", 50, 3.0, think_sec=0.05)

    cases = await execute_micro_load_cases()

    k6_data = None
    k6_path = os.getenv("K6_SUMMARY_JSON", "")
    if k6_path and os.path.exists(k6_path):
        try:
            k6_data = json.loads(Path(k6_path).read_text(encoding="utf-8"))
        except Exception:
            pass

    summary = generate_reports([baseline, stress_200, stress_500, spike_500, recovery_50], cases, k6_data)

    step_summary = os.getenv("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as f:
            f.write((SUMMARY_DIR / "summary.md").read_text(encoding="utf-8") + "\n")

    print(f"Load suite completed: {summary['passed']}/{summary['totalCases']} PASSED ({summary['passRate']}%) | Status={summary['overallStatus']}")
    if summary["overallStatus"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main_async())
