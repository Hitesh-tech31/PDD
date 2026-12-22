"""Builds the comprehensive Excel Analysis Report (RechargeMe_Test_Report.xlsx)
and Markdown Test Summary (RechargeMe_Test_Summary.md) from REAL execution JSON outputs:
  - master_suite_results.json (300+ unique Unit/Validation/Functional/UI-UX/Deployment tests)
  - selenium_results.json (Live headless Chrome Selenium WebDriver E2E tests)
  - load_test_results.json (300 virtual users x 60s baseline load test)
  - Appium Node.js mobile E2E inventory (honestly marked Ready / Pending Device)
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

REPO_ROOT = Path(__file__).resolve().parents[2]
REPORTS_DIR = REPO_ROOT / "testing" / "reports"
MASTER_JSON = REPORTS_DIR / "master_suite_results.json"
SELENIUM_JSON = REPORTS_DIR / "selenium_results.json"
LOAD_JSON = REPORTS_DIR / "load_test_results.json"
XLSX_OUT = REPORTS_DIR / "RechargeMe_Test_Report.xlsx"
MD_OUT = REPORTS_DIR / "RechargeMe_Test_Summary.md"

# Palette matching RechargeMe branding
DARK_SLATE = "0F172A"
EMERALD = "10B981"
EMERALD_DARK = "047857"
EMERALD_SOFT = "ECFDF5"
AMBER = "F59E0B"
AMBER_SOFT = "FFFBEB"
ROSE = "E11D48"
ROSE_SOFT = "FFF1F2"
SKY = "0EA5E9"
SKY_SOFT = "F0F9FF"
ICE = "F8FAFC"
BORDER_COLOR = "CBD5E1"
WHITE = "FFFFFF"

THIN_BORDER = Border(
    left=Side(style="thin", color=BORDER_COLOR),
    right=Side(style="thin", color=BORDER_COLOR),
    top=Side(style="thin", color=BORDER_COLOR),
    bottom=Side(style="thin", color=BORDER_COLOR),
)


def _style_header(ws, row_idx: int, num_cols: int, bg: str = DARK_SLATE) -> None:
    for c in range(1, num_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = PatternFill("solid", fgColor=bg)
        cell.font = Font(name="Calibri", size=10, bold=True, color=WHITE)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER
    ws.row_dimensions[row_idx].height = 24


def _status_fill(status: str) -> tuple[PatternFill, Font]:
    s = status.upper()
    if s == "PASS":
        return PatternFill("solid", fgColor=EMERALD_SOFT), Font(name="Calibri", size=9.5, bold=True, color=EMERALD_DARK)
    if s == "FAIL":
        return PatternFill("solid", fgColor=ROSE_SOFT), Font(name="Calibri", size=9.5, bold=True, color=ROSE)
    return PatternFill("solid", fgColor=AMBER_SOFT), Font(name="Calibri", size=9.5, bold=True, color="92400E")


def _auto_widths(ws, widths: Dict[int, float]) -> None:
    for col_idx, width in widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width


APPIUM_INVENTORY = [
    ("APP-001", "01_auth.spec.js", "Auth & Config", "Displays Sign In screen and Server URL preset switcher", "Ready (No Device Attached)"),
    ("APP-002", "01_auth.spec.js", "Auth & Config", "Rejects invalid credentials with error banner", "Ready (No Device Attached)"),
    ("APP-003", "01_auth.spec.js", "Auth & Config", "Navigates to Create Account and back cleanly", "Ready (No Device Attached)"),
    ("APP-004", "01_auth.spec.js", "Auth & Config", "Signs in successfully and persists session onto Dashboard", "Ready (No Device Attached)"),
    ("APP-005", "01_auth.spec.js", "Auth & Config", "Opens Forgot Password reset flow cleanly", "Ready (No Device Attached)"),
    ("APP-006", "02_explore_map.spec.js", "Explore Map", "Renders map, GPS badge, and Show All radius pill", "Ready (No Device Attached)"),
    ("APP-007", "02_explore_map.spec.js", "Explore Map", "Searches area via backend geo proxy and updates map", "Ready (No Device Attached)"),
    ("APP-008", "02_explore_map.spec.js", "Explore Map", "Toggles Both / Map / List display modes smoothly", "Ready (No Device Attached)"),
    ("APP-009", "02_explore_map.spec.js", "Explore Map", "Filters and Show All charger discovery update cards", "Ready (No Device Attached)"),
    ("APP-010", "03_chargers_crud.spec.js", "Chargers CRUD", "Opens 3-step Create Recharge Point modal", "Ready (No Device Attached)"),
    ("APP-011", "03_chargers_crud.spec.js", "Chargers CRUD", "Publishes recharge point with connectors & private note", "Ready (No Device Attached)"),
    ("APP-012", "03_chargers_crud.spec.js", "Chargers CRUD", "Toggles charger status Online -> Offline -> Online", "Ready (No Device Attached)"),
    ("APP-013", "04_requests_pins_profile.spec.js", "Requests & Profile", "Switches Incoming/Outgoing tabs & status pills", "Ready (No Device Attached)"),
    ("APP-014", "04_requests_pins_profile.spec.js", "Requests & Profile", "Opens Analytics & switches Personal/Community scope", "Ready (No Device Attached)"),
    ("APP-015", "04_requests_pins_profile.spec.js", "Requests & Profile", "Updates profile privacy toggle and saves", "Ready (No Device Attached)"),
    ("APP-016", "04_requests_pins_profile.spec.js", "Requests & Profile", "Signs out cleanly back to Sign In screen", "Ready (No Device Attached)"),
]


def build_report() -> None:
    master = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    selenium = json.loads(SELENIUM_JSON.read_text(encoding="utf-8")) if SELENIUM_JSON.exists() else {"total": 0, "passed": 0, "failed": 0, "cases": []}
    load = json.loads(LOAD_JSON.read_text(encoding="utf-8")) if LOAD_JSON.exists() else None

    all_cases: List[Dict[str, Any]] = list(master["cases"]) + list(selenium["cases"])
    total_executed = len(all_cases)
    total_pass = sum(1 for c in all_cases if c["status"] == "PASS")
    total_fail = total_executed - total_pass
    overall_rate = round((total_pass / total_executed) * 100.0, 2) if total_executed else 0.0

    # Category summary
    by_cat: Dict[str, Dict[str, int]] = {}
    for c in all_cases:
        entry = by_cat.setdefault(c["category"], {"total": 0, "pass": 0, "fail": 0})
        entry["total"] += 1
        entry["pass" if c["status"] == "PASS" else "fail"] += 1

    deployable = (
        total_fail == 0
        and by_cat.get("Deployment Testing", {}).get("fail", 1) == 0
        and (load is None or load["error_rate_pct"] < 5.0)
    )
    deploy_status = "DEPLOYABLE (READY)" if deployable else (
        "DEPLOYABLE WITH NOTES" if total_fail == 0 else "ACTION REQUIRED"
    )

    wb = Workbook()

    # ============================================================
    # SHEET 1: EXECUTIVE SUMMARY
    # ============================================================
    ws = wb.active
    ws.title = "Executive Summary"
    ws.views.sheetView[0].showGridLines = False

    ws.merge_cells("A1:H2")
    banner = ws["A1"]
    banner.value = "RechargeMe — Master QA, E2E & Load Testing Report"
    banner.fill = PatternFill("solid", fgColor=DARK_SLATE)
    banner.font = Font(name="Calibri", size=18, bold=True, color=WHITE)
    banner.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 22

    ws.merge_cells("A3:H3")
    sub = ws["A3"]
    sub.value = (
        f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}  |  "
        f"Deployable Status: {deploy_status}  |  "
        f"Stack: React + Vite · FastAPI · MongoDB Atlas (2dsphere) · Expo React Native"
    )
    sub.fill = PatternFill("solid", fgColor=EMERALD_SOFT if total_fail == 0 else AMBER_SOFT)
    sub.font = Font(name="Calibri", size=10, bold=True, color=EMERALD_DARK if total_fail == 0 else "92400E")
    sub.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[3].height = 22

    # KPI Cards Row 5-7
    kpis = [
        ("A", "B", "TOTAL EXECUTED CASES", total_executed, DARK_SLATE),
        ("C", "D", "PASSED", f"{total_pass} ({overall_rate}%)", EMERALD_DARK),
        ("E", "F", "FAILED", total_fail, ROSE if total_fail else EMERALD_DARK),
        ("G", "H", "DEPLOYABLE STATUS", "YES · GO" if total_fail == 0 else "REVIEW", EMERALD_DARK if total_fail == 0 else "92400E"),
    ]
    for c1, c2, lbl, val, color in kpis:
        ws.merge_cells(f"{c1}5:{c2}5")
        ws.merge_cells(f"{c1}6:{c2}6")
        lcell = ws[f"{c1}5"]
        vcell = ws[f"{c1}6"]
        lcell.value = lbl
        vcell.value = val
        lcell.fill = PatternFill("solid", fgColor=ICE)
        vcell.fill = PatternFill("solid", fgColor=WHITE)
        lcell.font = Font(name="Calibri", size=8.5, bold=True, color="64748B")
        vcell.font = Font(name="Calibri", size=15, bold=True, color=color)
        lcell.alignment = Alignment(horizontal="center", vertical="center")
        vcell.alignment = Alignment(horizontal="center", vertical="center")
        for r in (5, 6):
            for col in (c1, c2):
                ws[f"{col}{r}"].border = THIN_BORDER
    ws.row_dimensions[5].height = 18
    ws.row_dimensions[6].height = 30

    # Category Breakdown Table
    ws["A8"].value = "Test Category Summary"
    ws["A8"].font = Font(name="Calibri", size=12, bold=True, color=DARK_SLATE)
    ws.row_dimensions[8].height = 22

    cat_headers = ["Category", "Total", "Passed", "Failed", "Pass Rate %", "Status", "Notes / Scope", ""]
    ws.merge_cells("G9:H9")
    for idx, h in enumerate(cat_headers[:7], start=1):
        ws.cell(row=9, column=idx, value=h)
    _style_header(ws, 9, 8)

    notes_map = {
        "Unit Testing": "Argon2id, JWT, PIN crypto, Geo jitter, Haversine, Models",
        "Validation Testing": "Pydantic v2 bounds, enums, URL, password & PIN rules",
        "Functional Testing": "Full Auth/CRUD/Nearby/PIN/Lockout/Review/Analytics flows",
        "UI/UX Testing": "Web/Mobile UI contracts + Live Chrome Selenium E2E",
        "Deployment Testing": "Live Health, OpenAPI, CORS, Atlas Indexes, Security, Build",
    }
    row = 10
    for cat in ["Unit Testing", "Validation Testing", "Functional Testing", "UI/UX Testing", "Deployment Testing"]:
        st = by_cat.get(cat, {"total": 0, "pass": 0, "fail": 0})
        rate = round((st["pass"] / st["total"]) * 100.0, 2) if st["total"] else 0.0
        status_str = "PASS" if st["fail"] == 0 else "FAIL"
        ws.merge_cells(f"G{row}:H{row}")
        vals = [cat, st["total"], st["pass"], st["fail"], rate, status_str, notes_map.get(cat, "")]
        for ci, v in enumerate(vals, start=1):
            c = ws.cell(row=row, column=ci, value=v)
            c.border = THIN_BORDER
            c.font = Font(name="Calibri", size=10, color=DARK_SLATE, bold=(ci == 1))
            c.alignment = Alignment(horizontal="center" if ci in (2, 3, 4, 5, 6) else "left", vertical="center")
        ws.cell(row=row, column=8).border = THIN_BORDER
        fill, font = _status_fill(status_str)
        ws.cell(row=row, column=6).fill = fill
        ws.cell(row=row, column=6).font = font
        ws.row_dimensions[row].height = 20
        row += 1

    # Totals row
    ws.merge_cells(f"G{row}:H{row}")
    totals = ["TOTAL (Executed)", total_executed, total_pass, total_fail, overall_rate, "PASS" if total_fail == 0 else "FAIL", "Includes live Selenium WebDriver E2E"]
    for ci, v in enumerate(totals, start=1):
        c = ws.cell(row=row, column=ci, value=v)
        c.fill = PatternFill("solid", fgColor="E2E8F0")
        c.font = Font(name="Calibri", size=10, bold=True, color=DARK_SLATE)
        c.border = THIN_BORDER
        c.alignment = Alignment(horizontal="center" if ci in (2, 3, 4, 5, 6) else "left", vertical="center")
    ws.cell(row=row, column=8).border = THIN_BORDER
    ws.row_dimensions[row].height = 22

    # Additional Suites Summary (Selenium, Appium, Load Test)
    sr = row + 2
    ws.cell(row=sr, column=1, value="End-to-End & Load Testing Summary").font = Font(name="Calibri", size=12, bold=True, color=DARK_SLATE)
    ws.merge_cells(f"G{sr+1}:H{sr+1}")
    for ci, h in enumerate(["Suite / Tool", "Cases / Load", "Passed / OK", "Failed", "Metric", "Status", "Key Result / Environment"], start=1):
        ws.cell(row=sr + 1, column=ci, value=h)
    _style_header(ws, sr + 1, 8, bg="1E293B")

    ext_rows = [
        ("Selenium WebDriver (Chrome)", selenium["total"], selenium["passed"], selenium["failed"], f"{selenium.get('pass_rate_pct', 0)}%", "PASS" if selenium["failed"] == 0 and selenium["total"] > 0 else "FAIL", "Live Chrome E2E against :5173 + :8000 + Atlas"),
        ("Appium + WebdriverIO (Node.js)", len(APPIUM_INVENTORY), 0, 0, "Syntax OK", "PENDING", "Suite ready in testing/appium/ (no adb device attached)"),
    ]
    if load:
        ext_rows.append(
            (
                f"Load Test ({load['virtual_users']} VU × {load['duration_target_sec']}s)",
                load["total_requests"],
                load["successful_requests"],
                load["failed_requests"],
                f"{load['requests_per_second']} RPS",
                "PASS" if load["error_rate_pct"] < 5.0 else "REVIEW",
                f"Avg {load['latency']['avg_ms']}ms | P95 {load['latency']['p95_ms']}ms | Err {load['error_rate_pct']}%",
            )
        )
    er = sr + 2
    for vals in ext_rows:
        ws.merge_cells(f"G{er}:H{er}")
        for ci, v in enumerate(vals, start=1):
            c = ws.cell(row=er, column=ci, value=v)
            c.border = THIN_BORDER
            c.font = Font(name="Calibri", size=9.5, bold=(ci == 1), color=DARK_SLATE)
            c.alignment = Alignment(horizontal="center" if ci in (2, 3, 4, 5, 6) else "left", vertical="center")
        ws.cell(row=er, column=8).border = THIN_BORDER
        fill, font = _status_fill(vals[5])
        ws.cell(row=er, column=6).fill = fill
        ws.cell(row=er, column=6).font = font
        ws.row_dimensions[er].height = 20
        er += 1

    # Charts on Executive Summary
    bar = BarChart()
    bar.type = "col"
    bar.title = "Test Cases by Category (Passed vs Failed)"
    bar.y_axis.title = "Test Cases"
    data_ref = Reference(ws, min_col=3, max_col=4, min_row=9, max_row=14)
    cats_ref = Reference(ws, min_col=1, min_row=10, max_row=14)
    bar.add_data(data_ref, titles_from_data=True)
    bar.set_categories(cats_ref)
    bar.series[0].graphicalProperties.solidFill = EMERALD
    bar.series[1].graphicalProperties.solidFill = ROSE
    bar.width = 16
    bar.height = 9.5
    ws.add_chart(bar, f"A{er + 2}")

    pie = PieChart()
    pie.title = "Distribution by Testing Category"
    p_data = Reference(ws, min_col=2, min_row=9, max_row=14)
    p_cats = Reference(ws, min_col=1, min_row=10, max_row=14)
    pie.add_data(p_data, titles_from_data=True)
    pie.set_categories(p_cats)
    pie.dataLabels = DataLabelList()
    pie.dataLabels.showPercent = True
    pie.width = 14
    pie.height = 9.5
    ws.add_chart(pie, f"E{er + 2}")

    _auto_widths(ws, {1: 28, 2: 14, 3: 14, 4: 11, 5: 13, 6: 12, 7: 26, 8: 22})

    # ============================================================
    # SHEET 2: ALL TEST CASES (320+)
    # ============================================================
    ws2 = wb.create_sheet("All Test Cases")
    headers2 = ["Test ID", "Category", "Module", "Test Case Title", "Precondition", "Steps", "Expected Result", "Actual Result", "Status", "Duration (ms)", "Source"]
    for ci, h in enumerate(headers2, start=1):
        ws2.cell(row=1, column=ci, value=h)
    _style_header(ws2, 1, len(headers2))
    for i, c in enumerate(all_cases, start=2):
        vals = [c["id"], c["category"], c["module"], c["title"], c["precondition"], c["steps"], c["expected"], c["actual"], c["status"], c["duration_ms"], c["source"]]
        for ci, v in enumerate(vals, start=1):
            cell = ws2.cell(row=i, column=ci, value=v)
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", size=9, color=DARK_SLATE, bold=(ci == 1))
            cell.alignment = Alignment(horizontal="center" if ci in (1, 9, 10) else "left", vertical="center", wrap_text=True)
            if i % 2 == 1 and ci != 9:
                cell.fill = PatternFill("solid", fgColor=ICE)
        fill, font = _status_fill(c["status"])
        ws2.cell(row=i, column=9).fill = fill
        ws2.cell(row=i, column=9).font = font
        ws2.row_dimensions[i].height = 20
    ws2.freeze_panes = "A2"
    ws2.auto_filter.ref = f"A1:K{len(all_cases) + 1}"
    _auto_widths(ws2, {1: 10, 2: 19, 3: 18, 4: 40, 5: 24, 6: 30, 7: 22, 8: 32, 9: 10, 10: 12, 11: 18})

    # ============================================================
    # SHEET 3: SELENIUM E2E REPORT
    # ============================================================
    ws3 = wb.create_sheet("Selenium E2E Report")
    ws3.merge_cells("A1:G1")
    ws3["A1"].value = f"Selenium WebDriver (Headless Chrome) E2E Report  —  {selenium['passed']}/{selenium['total']} Passed"
    ws3["A1"].fill = PatternFill("solid", fgColor=DARK_SLATE)
    ws3["A1"].font = Font(name="Calibri", size=13, bold=True, color=WHITE)
    ws3["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws3.row_dimensions[1].height = 26

    s_headers = ["Step ID", "Module", "Test Scenario", "Expected", "Actual Result", "Status", "Duration (ms)"]
    for ci, h in enumerate(s_headers, start=1):
        ws3.cell(row=2, column=ci, value=h)
    _style_header(ws3, 2, len(s_headers), bg=EMERALD_DARK)
    for i, c in enumerate(selenium["cases"], start=3):
        vals = [c["id"], c["module"], c["title"], c["expected"], c["actual"], c["status"], c["duration_ms"]]
        for ci, v in enumerate(vals, start=1):
            cell = ws3.cell(row=i, column=ci, value=v)
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", size=9.5, color=DARK_SLATE, bold=(ci == 1))
            cell.alignment = Alignment(horizontal="center" if ci in (1, 6, 7) else "left", vertical="center", wrap_text=True)
        fill, font = _status_fill(c["status"])
        ws3.cell(row=i, column=6).fill = fill
        ws3.cell(row=i, column=6).font = font
        ws3.row_dimensions[i].height = 22
    ws3.freeze_panes = "A3"
    _auto_widths(ws3, {1: 10, 2: 24, 3: 42, 4: 24, 5: 38, 6: 10, 7: 14})

    # ============================================================
    # SHEET 4: LOAD TEST (300 VU x 60s)
    # ============================================================
    ws4 = wb.create_sheet("Load Test (300 VU)")
    ws4.views.sheetView[0].showGridLines = False
    ws4.merge_cells("A1:H1")
    ws4["A1"].value = "Baseline / Load Test Report — 300 Concurrent Virtual Users × 60 Seconds"
    ws4["A1"].fill = PatternFill("solid", fgColor=DARK_SLATE)
    ws4["A1"].font = Font(name="Calibri", size=14, bold=True, color=WHITE)
    ws4["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws4.row_dimensions[1].height = 28

    if load:
        lkpis = [
            ("Target URL", load["target_url"]),
            ("Virtual Users", load["virtual_users"]),
            ("Duration (sec)", load["duration_actual_sec"]),
            ("Total Requests", load["total_requests"]),
            ("Requests / Sec (RPS)", load["requests_per_second"]),
            ("Error Rate (%)", f"{load['error_rate_pct']}%"),
            ("Avg Latency (ms)", load["latency"]["avg_ms"]),
            ("Min / P95 / Max (ms)", f"{load['latency']['min_ms']} / {load['latency']['p95_ms']} / {load['latency']['max_ms']}"),
        ]
        for idx, (k, v) in enumerate(lkpis, start=1):
            c_lbl = ws4.cell(row=3, column=idx, value=k)
            c_val = ws4.cell(row=4, column=idx, value=v)
            c_lbl.fill = PatternFill("solid", fgColor=ICE)
            c_lbl.font = Font(name="Calibri", size=8.5, bold=True, color="64748B")
            c_lbl.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c_lbl.border = THIN_BORDER
            c_val.fill = PatternFill("solid", fgColor=WHITE)
            c_val.font = Font(name="Calibri", size=11, bold=True, color=DARK_SLATE)
            c_val.alignment = Alignment(horizontal="center", vertical="center")
            c_val.border = THIN_BORDER
        ws4.row_dimensions[3].height = 22
        ws4.row_dimensions[4].height = 26

        # Endpoint Breakdown
        ws4.cell(row=6, column=1, value="Per-Endpoint Performance Breakdown").font = Font(name="Calibri", size=11, bold=True, color=DARK_SLATE)
        ep_headers = ["Endpoint", "Requests", "RPS", "Errors", "Error %", "Min (ms)", "Avg (ms)", "P95 (ms)", "Max (ms)"]
        for ci, h in enumerate(ep_headers, start=1):
            ws4.cell(row=7, column=ci, value=h)
        _style_header(ws4, 7, len(ep_headers), bg=EMERALD_DARK)
        er_idx = 8
        for ep in load["endpoints"]:
            vals = [ep["endpoint"], ep["requests"], ep["rps"], ep["errors"], ep["error_rate_pct"], ep["min_ms"], ep["avg_ms"], ep["p95_ms"], ep["max_ms"]]
            for ci, v in enumerate(vals, start=1):
                c = ws4.cell(row=er_idx, column=ci, value=v)
                c.border = THIN_BORDER
                c.font = Font(name="Calibri", size=9.5, bold=(ci == 1))
                c.alignment = Alignment(horizontal="left" if ci == 1 else "center", vertical="center")
            er_idx += 1

        # Latency Percentile Table for Chart
        pr = er_idx + 1
        ws4.cell(row=pr, column=1, value="Overall Latency Percentiles (ms)").font = Font(name="Calibri", size=11, bold=True, color=DARK_SLATE)
        ws4.cell(row=pr + 1, column=1, value="Metric")
        ws4.cell(row=pr + 1, column=2, value="ms")
        _style_header(ws4, pr + 1, 2, bg=DARK_SLATE)
        for offset, (lbl, val) in enumerate([
            ("Min", load["latency"]["min_ms"]),
            ("P50 (Median)", load["latency"]["p50_ms"]),
            ("Average", load["latency"]["avg_ms"]),
            ("P95", load["latency"]["p95_ms"]),
            ("P99", load["latency"]["p99_ms"]),
            ("Max", load["latency"]["max_ms"]),
        ], start=2):
            ws4.cell(row=pr + offset, column=1, value=lbl).border = THIN_BORDER
            ws4.cell(row=pr + offset, column=2, value=val).border = THIN_BORDER

        lbar = BarChart()
        lbar.title = "Response Time Distribution (ms)"
        lbar.y_axis.title = "Milliseconds"
        lbar.add_data(Reference(ws4, min_col=2, min_row=pr + 1, max_row=pr + 7), titles_from_data=True)
        lbar.set_categories(Reference(ws4, min_col=1, min_row=pr + 2, max_row=pr + 7))
        lbar.series[0].graphicalProperties.solidFill = SKY
        lbar.width = 14
        lbar.height = 8.5
        ws4.add_chart(lbar, f"D{pr}")

        # Time-Series Table
        tr = pr + 10
        ws4.cell(row=tr, column=1, value="5-Second Time-Series Throughput & Latency").font = Font(name="Calibri", size=11, bold=True, color=DARK_SLATE)
        for ci, h in enumerate(["Window", "Requests", "RPS", "OK", "Errors", "Avg (ms)", "P95 (ms)"], start=1):
            ws4.cell(row=tr + 1, column=ci, value=h)
        _style_header(ws4, tr + 1, 7, bg="1E293B")
        for idx, b in enumerate(load["timeseries_5s"], start=2):
            vals = [b["window"], b["requests"], b["rps"], b["ok"], b["errors"], b["avg_ms"], b["p95_ms"]]
            for ci, v in enumerate(vals, start=1):
                c = ws4.cell(row=tr + idx, column=ci, value=v)
                c.border = THIN_BORDER
                c.alignment = Alignment(horizontal="center", vertical="center")
        last_ts = tr + 1 + len(load["timeseries_5s"])
        line = LineChart()
        line.title = "Requests per Second (RPS) Over 60 Seconds"
        line.y_axis.title = "RPS"
        line.add_data(Reference(ws4, min_col=3, min_row=tr + 1, max_row=last_ts), titles_from_data=True)
        line.set_categories(Reference(ws4, min_col=1, min_row=tr + 2, max_row=last_ts))
        line.series[0].graphicalProperties.line.solidFill = EMERALD
        line.width = 16
        line.height = 8.5
        ws4.add_chart(line, f"I{tr}")

        _auto_widths(ws4, {1: 36, 2: 14, 3: 12, 4: 12, 5: 13, 6: 13, 7: 14, 8: 19, 9: 13})
    else:
        ws4["A3"].value = "Load test results file not found."

    # ============================================================
    # SHEET 5: APPIUM MOBILE E2E INVENTORY (NODE.JS)
    # ============================================================
    ws5 = wb.create_sheet("Appium Mobile E2E")
    ws5.merge_cells("A1:E1")
    ws5["A1"].value = "Node.js Appium + WebdriverIO Mobile E2E Test Suite (testing/appium/)"
    ws5["A1"].fill = PatternFill("solid", fgColor=DARK_SLATE)
    ws5["A1"].font = Font(name="Calibri", size=13, bold=True, color=WHITE)
    ws5["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws5.row_dimensions[1].height = 26

    for ci, h in enumerate(["Case ID", "Spec File", "Module", "Test Scenario", "Execution Status"], start=1):
        ws5.cell(row=2, column=ci, value=h)
    _style_header(ws5, 2, 5, bg="1E293B")
    for idx, row_vals in enumerate(APPIUM_INVENTORY, start=3):
        for ci, v in enumerate(row_vals, start=1):
            c = ws5.cell(row=idx, column=ci, value=v)
            c.border = THIN_BORDER
            c.font = Font(name="Calibri", size=9.5, bold=(ci == 1))
            c.alignment = Alignment(horizontal="center" if ci in (1, 5) else "left", vertical="center")
        fill, font = _status_fill("PENDING")
        ws5.cell(row=idx, column=5).fill = fill
        ws5.cell(row=idx, column=5).font = font
        ws5.row_dimensions[idx].height = 20
    _auto_widths(ws5, {1: 11, 2: 30, 3: 20, 4: 50, 5: 28})

    wb.save(XLSX_OUT)
    print(f"Saved Excel report: {XLSX_OUT} ({XLSX_OUT.stat().st_size // 1024} KB)")

    # ============================================================
    # MARKDOWN SUMMARY
    # ============================================================
    lines = [
        "# RechargeMe — Master QA, Selenium E2E, Appium & Load Test Report",
        "",
        f"- **Generated**: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- **Deployable Status**: **{deploy_status}**",
        f"- **Total Executed Unique Test Cases**: **{total_executed}** (**{total_pass} Passed**, **{total_fail} Failed**, **{overall_rate}% Pass Rate**)",
        f"- **Excel Workbook**: `testing/reports/RechargeMe_Test_Report.xlsx`",
        "",
        "## Category Breakdown",
        "",
        "| Category | Total | Passed | Failed | Pass Rate | Status |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for cat in ["Unit Testing", "Validation Testing", "Functional Testing", "UI/UX Testing", "Deployment Testing"]:
        st = by_cat.get(cat, {"total": 0, "pass": 0, "fail": 0})
        rate = round((st["pass"] / st["total"]) * 100.0, 2) if st["total"] else 0.0
        lines.append(f"| {cat} | {st['total']} | {st['pass']} | {st['fail']} | {rate}% | {'PASS' if st['fail']==0 else 'FAIL'} |")
    lines.append(f"| **TOTAL** | **{total_executed}** | **{total_pass}** | **{total_fail}** | **{overall_rate}%** | **{'PASS' if total_fail==0 else 'FAIL'}** |")
    lines.append("")
    if load:
        lines.extend([
            f"## Baseline / Load Test ({load['virtual_users']} Virtual Users × {load['duration_actual_sec']}s)",
            "",
            "| Metric | Result |",
            "|---|---|",
            f"| Total Requests | **{load['total_requests']}** ({load['successful_requests']} OK, {load['failed_requests']} failed) |",
            f"| Error Rate | **{load['error_rate_pct']}%** |",
            f"| Requests per Second (RPS) | **{load['requests_per_second']} req/sec** |",
            f"| Min Latency | **{load['latency']['min_ms']} ms** |",
            f"| Average Latency | **{load['latency']['avg_ms']} ms** |",
            f"| P50 (Median) | **{load['latency']['p50_ms']} ms** |",
            f"| P95 Latency | **{load['latency']['p95_ms']} ms** |",
            f"| P99 Latency | **{load['latency']['p99_ms']} ms** |",
            f"| Max Latency | **{load['latency']['max_ms']} ms** |",
            "",
            "### Per-Endpoint Breakdown",
            "",
            "| Endpoint | Requests | RPS | Error % | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ])
        for ep in load["endpoints"]:
            lines.append(
                f"| `{ep['endpoint']}` | {ep['requests']} | {ep['rps']} | {ep['error_rate_pct']}% | {ep['min_ms']} | {ep['avg_ms']} | {ep['p95_ms']} | {ep['max_ms']} |"
            )
        lines.append("")

    lines.extend([
        "## Mobile Appium Suite (`testing/appium/`)",
        "",
        f"- Standalone **Node.js + WebdriverIO + Appium 2** suite containing **{len(APPIUM_INVENTORY)} mobile E2E scenarios** across 4 spec files (`node --check` syntax verified).",
        "- Status: **Ready (Pending Android Emulator / Physical Device via `adb`)** — run `npm test` inside `testing/appium/` once an emulator or device is connected.",
        "",
    ])
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved Markdown summary: {MD_OUT}")


if __name__ == "__main__":
    build_report()
