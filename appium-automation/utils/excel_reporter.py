from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from config import config

HEADER_FILL = PatternFill("solid", fgColor="1B5E20")
HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
PASS_FILL = PatternFill("solid", fgColor="DCFCE7")
PASS_FONT = Font(bold=True, color="15803D")
FAIL_FILL = PatternFill("solid", fgColor="FEE2E2")
FAIL_FONT = Font(bold=True, color="B91C1C")
SKIP_FILL = PatternFill("solid", fgColor="FEF3C7")
SKIP_FONT = Font(bold=True, color="92400E")


def _style_header(ws, fill=HEADER_FILL):
    ws.freeze_panes = "A2"
    for cell in ws[1]:
        cell.fill = fill
        cell.font = HEADER_FONT
        cell.alignment = Alignment(vertical="center", horizontal="left", wrap_text=True)
    ws.row_dimensions[1].height = 24


def _populate_test_sheet(ws, rows):
    headers = [
        "Test ID", "Module", "Test Name", "Priority", "Status",
        "Execution Time", "Preconditions", "Test Steps", "Test Data",
        "Expected Result", "Actual Result", "Failure Reason", "Screenshot"
    ]
    ws.append(headers)
    _style_header(ws)

    widths = [18, 22, 42, 12, 12, 15, 30, 42, 26, 36, 38, 32, 28]
    for idx, w in enumerate(widths, start=1):
        col_letter = ws.cell(row=1, column=idx).column_letter
        ws.column_dimensions[col_letter].width = w

    for r in rows:
        ws.append([
            r["testId"],
            r["module"],
            r["testName"],
            r["priority"],
            r["status"],
            f"{r['executionTimeMs']} ms",
            r["preconditions"],
            r["steps"],
            r.get("testData", "N/A"),
            r["expectedResult"],
            r["actualResult"],
            r.get("failureReason", ""),
            r.get("screenshot", ""),
        ])
        row_num = ws.max_row
        st_cell = ws.cell(row=row_num, column=5)
        st = r["status"].upper()
        if st == "PASS":
            st_cell.fill, st_cell.font = PASS_FILL, PASS_FONT
        elif st == "FAIL":
            st_cell.fill, st_cell.font = FAIL_FILL, FAIL_FONT
        else:
            st_cell.fill, st_cell.font = SKIP_FILL, SKIP_FONT


def generate_excel_reports(results: list, summary: dict) -> Path:
    config.EXCEL_DIR.mkdir(parents=True, exist_ok=True)

    passed = [r for r in results if r["status"] == "PASS"]
    failed = [r for r in results if r["status"] == "FAIL"]
    skipped = [r for r in results if r["status"] in ("SKIPPED", "BLOCKED")]

    wb = Workbook()
    ws_exec = wb.active
    ws_exec.title = "Executed Test Cases"
    _populate_test_sheet(ws_exec, results)

    ws_pass = wb.create_sheet("Passed Tests")
    _populate_test_sheet(ws_pass, passed)

    ws_fail = wb.create_sheet("Failed Tests")
    _populate_test_sheet(ws_fail, failed)

    ws_skip = wb.create_sheet("Skipped Tests")
    _populate_test_sheet(ws_skip, skipped)

    # Sheet 5: Execution Metrics
    ws_metrics = wb.create_sheet("Execution Metrics")
    ws_metrics.append(["Metric", "Value"])
    _style_header(ws_metrics)
    ws_metrics.column_dimensions["A"].width = 32
    ws_metrics.column_dimensions["B"].width = 48
    metrics = [
        ("Target Mobile URL", summary["baseUrl"]),
        ("Appium Server", summary["appiumServer"]),
        ("Device", summary["device"]),
        ("Android Version", summary["androidVersion"]),
        ("App Version", summary["appVersion"]),
        ("Build Number", summary["buildNumber"]),
        ("Commit SHA", summary["commitSha"]),
        ("Branch", summary["branchName"]),
        ("Execution Date", summary["timestamp"]),
        ("Total Test Cases", summary["total"]),
        ("Executed", summary["executed"]),
        ("Passed", summary["passed"]),
        ("Failed", summary["failed"]),
        ("Skipped", summary["skipped"]),
        ("Pass Percentage", f"{summary['passRate']}%"),
        ("Execution Duration", f"{summary['durationMs'] / 1000:.2f} s"),
        ("Overall Status", summary["overallStatus"]),
    ]
    for k, v in metrics:
        ws_metrics.append([k, v])

    # Sheet 6: Defect Summary
    ws_def = wb.create_sheet("Defect Summary")
    ws_def.append(["Defect ID", "Test ID", "Module", "Priority", "Failure Reason", "Screenshot"])
    _style_header(ws_def, FAIL_FILL if failed else HEADER_FILL)
    for col, w in zip("ABCDEF", [16, 18, 22, 14, 54, 28]):
        ws_def.column_dimensions[col].width = w
    if not failed:
        ws_def.append(["NONE", "-", "All Modules", "None", "0 defects found in mobile Appium run.", "-"])
    else:
        for i, f in enumerate(failed, 1):
            ws_def.append([f"DEF_MOB_{i:03d}", f["testId"], f["module"], f["priority"], f.get("failureReason", ""), f.get("screenshot", "")])

    # Sheet 7: Pass Rate Summary
    ws_rate = wb.create_sheet("Pass Rate Summary")
    ws_rate.append(["Module", "Total", "Passed", "Failed", "Skipped", "Pass Rate (%)"])
    _style_header(ws_rate)
    for col, w in zip("ABCDEF", [26, 12, 12, 12, 12, 16]):
        ws_rate.column_dimensions[col].width = w
    for mod, m in summary["byModule"].items():
        rate = round((m["passed"] / m["total"] * 100), 2) if m["total"] else 0.0
        ws_rate.append([mod, m["total"], m["passed"], m["failed"], m["skipped"], rate])

    master_path = config.EXCEL_DIR / "Automation_Test_Report.xlsx"
    wb.save(master_path)

    for fname, subset in [
        ("Passed_Test_Cases.xlsx", passed),
        ("Failed_Test_Cases.xlsx", failed),
    ]:
        w_sub = Workbook()
        _populate_test_sheet(w_sub.active, subset)
        w_sub.active.title = fname.replace(".xlsx", "")
        w_sub.save(config.EXCEL_DIR / fname)

    w_sum = Workbook()
    ws_s = w_sum.active
    ws_s.title = "Execution Summary"
    ws_s.append(["Metric", "Value"])
    _style_header(ws_s)
    ws_s.column_dimensions["A"].width = 32
    ws_s.column_dimensions["B"].width = 48
    for k, v in metrics:
        ws_s.append([k, v])
    w_sum.save(config.EXCEL_DIR / "Execution_Summary.xlsx")

    return master_path
