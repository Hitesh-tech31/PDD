"""Generates the 4 individual deliverable Excel reports for GitHub Actions artifacts
AND writes the structured 4-table summary + 5 collapsible <details> case tables to
$GITHUB_STEP_SUMMARY (and local testing/reports/ci_step_summary.md).
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

REPO_ROOT = Path(__file__).resolve().parents[2]
REPORTS_DIR = REPO_ROOT / "testing" / "reports"
ARTIFACTS_DIR = REPORTS_DIR / "artifacts"

DARK = "0F172A"
SLATE = "1E293B"
EMERALD = "10B981"
EMERALD_DARK = "047857"
EMERALD_SOFT = "ECFDF5"
ROSE = "E11D48"
ROSE_SOFT = "FFF1F2"
ICE = "F8FAFC"
BORDER = Border(
    left=Side(style="thin", color="CBD5E1"),
    right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"),
    bottom=Side(style="thin", color="CBD5E1"),
)

BACKEND_CATS = {"Unit Testing", "Validation Testing", "Functional Testing", "Deployment Testing"}
UIUX_CATS = {"UI/UX Testing"}


def _header(ws, row: int, cols: int, bg: str = DARK) -> None:
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = PatternFill("solid", fgColor=bg)
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row].height = 22


def _add_cases_sheet(wb: Workbook, sheet_name: str, title: str, cases: List[Dict[str, Any]], use_active: bool = False):
    ws = wb.active if use_active else wb.create_sheet(title=sheet_name)
    ws.title = sheet_name
    ws.merge_cells("A1:G1")
    ws["A1"].value = title
    ws["A1"].fill = PatternFill("solid", fgColor=DARK)
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 25

    headers = ["ID", "Category", "Module", "Title", "Expected", "Actual Result", "Status"]
    for ci, h in enumerate(headers, start=1):
        ws.cell(row=2, column=ci, value=h)
    _header(ws, 2, len(headers), bg=EMERALD_DARK)

    for i, c in enumerate(cases, start=3):
        vals = [
            c.get("id", ""),
            c.get("category", ""),
            c.get("module", ""),
            c.get("title", ""),
            c.get("expected", ""),
            c.get("actual", ""),
            c.get("status", ""),
        ]
        for ci, v in enumerate(vals, start=1):
            cell = ws.cell(row=i, column=ci, value=str(v))
            cell.border = BORDER
            cell.font = Font(name="Calibri", size=9, bold=(ci == 1))
            cell.alignment = Alignment(horizontal="center" if ci in (1, 7) else "left", vertical="center", wrap_text=True)
        st = str(c.get("status", "")).upper()
        ws.cell(row=i, column=7).fill = PatternFill("solid", fgColor=EMERALD_SOFT if st == "PASS" else ROSE_SOFT)
        ws.cell(row=i, column=7).font = Font(name="Calibri", size=9, bold=True, color=EMERALD_DARK if st == "PASS" else ROSE)
    ws.freeze_panes = "A3"
    ws.auto_filter.ref = f"A2:G{max(len(cases), 1) + 2}"
    for idx, w in enumerate([10, 22, 24, 44, 24, 34, 10], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    return ws


def _write_case_xlsx(path: Path, title: str, cases: List[Dict[str, Any]], extra_sheet: Tuple[str, str, List[Dict[str, Any]]] | None = None) -> None:
    wb = Workbook()
    _add_cases_sheet(wb, "Test Cases", title, cases, use_active=True)
    if extra_sheet:
        _add_cases_sheet(wb, extra_sheet[0], extra_sheet[1], extra_sheet[2], use_active=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def _write_master_xlsx(
    path: Path,
    report_rows: List[Tuple[int, str, str, str, int, int, int]],
    category_rows: List[Tuple[str, int, int, int]],
    suite_rows: List[Tuple[str, int, int, int]],
    cases_1a: List[Dict[str, Any]],
    cases_1b: List[Dict[str, Any]],
    sel_cases: List[Dict[str, Any]],
    mob_cases: List[Dict[str, Any]],
    load_checks: List[Dict[str, Any]],
) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Executive Summary"
    ws.merge_cells("A1:G1")
    ws["A1"].value = "RechargeMe — Master Consolidated QA, E2E & Load Report"
    ws["A1"].fill = PatternFill("solid", fgColor=DARK)
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    # Table 1: 4 Deliverable Reports
    ws.cell(row=3, column=1, value="1. 4 Separate Deliverable Reports").font = Font(bold=True, size=11, color=DARK)
    hdr1 = ["#", "Report Name", "Artifact Name", "Workbook File", "Total", "Passed", "Failed"]
    for ci, h in enumerate(hdr1, start=1):
        ws.cell(row=4, column=ci, value=h)
    _header(ws, 4, 7, bg=EMERALD_DARK)
    for ri, (num, name, art, fname, tot, pas, fail) in enumerate(report_rows, start=5):
        for ci, v in enumerate([num, name, art, fname, tot, pas, fail], start=1):
            cell = ws.cell(row=ri, column=ci, value=v)
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="center" if ci in (1, 5, 6, 7) else "left", vertical="center")

    # Table 2: Category Breakdown
    r2 = 10
    ws.cell(row=r2, column=1, value="2. Category Breakdown").font = Font(bold=True, size=11, color=DARK)
    for ci, h in enumerate(["Test Category", "Total", "Passed", "Failed", "Pass Rate %", "Status"], start=1):
        ws.cell(row=r2 + 1, column=ci, value=h)
    _header(ws, r2 + 1, 6, bg=SLATE)
    for idx, (cat, tot, pas, fail) in enumerate(category_rows, start=r2 + 2):
        pct = round((pas / tot) * 100.0, 2) if tot else 0.0
        st = "PASS" if fail == 0 else "FAIL"
        for ci, v in enumerate([cat, tot, pas, fail, pct, st], start=1):
            cell = ws.cell(row=idx, column=ci, value=v)
            cell.border = BORDER
            cell.font = Font(size=9, bold=(cat.startswith("Total")))
            cell.alignment = Alignment(horizontal="left" if ci == 1 else "center")

    # Table 3: Suite Breakdown
    r3 = r2 + 2 + len(category_rows) + 1
    ws.cell(row=r3, column=1, value="3. Suite Breakdown").font = Font(bold=True, size=11, color=DARK)
    for ci, h in enumerate(["Automated Suite", "Total", "Passed", "Failed", "Pass Rate %", "Status"], start=1):
        ws.cell(row=r3 + 1, column=ci, value=h)
    _header(ws, r3 + 1, 6, bg=SLATE)
    for idx, (sname, tot, pas, fail) in enumerate(suite_rows, start=r3 + 2):
        pct = round((pas / tot) * 100.0, 2) if tot else 0.0
        st = "PASS" if fail == 0 else "FAIL"
        for ci, v in enumerate([sname, tot, pas, fail, pct, st], start=1):
            cell = ws.cell(row=idx, column=ci, value=v)
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="left" if ci == 1 else "center")

    for idx, w in enumerate([8, 36, 36, 40, 12, 12, 12], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    _add_cases_sheet(wb, "1A Backend & API", f"Report 1A — Backend, Security, Validation & API ({len(cases_1a)} Cases)", cases_1a)
    _add_cases_sheet(wb, "1B UI-UX Contracts", f"Report 1B — Frontend UI/UX & Component Contracts ({len(cases_1b)} Cases)", cases_1b)
    _add_cases_sheet(wb, "2 Web Selenium E2E", f"Report 2 — Selenium Headless Chrome Web E2E ({len(sel_cases)} Cases)", sel_cases)
    _add_cases_sheet(wb, "3 Mobile Appium-API", f"Report 3 — Mobile Appium Specs & API E2E ({len(mob_cases)} Cases)", mob_cases)
    _add_cases_sheet(wb, "4 Load SLA Checks", f"Report 4 — Baseline Load & Endpoint SLA Checks ({len(load_checks)} Checks)", load_checks)

    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def _write_load_xlsx(path: Path, load: Dict[str, Any], load_checks: List[Dict[str, Any]]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Baseline Load (300 VU)"
    ws.merge_cells("A1:I1")
    ws["A1"].value = f"RechargeMe Baseline Load Test — {load['virtual_users']} VUs × {load['duration_actual_sec']}s"
    ws["A1"].fill = PatternFill("solid", fgColor=DARK)
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 25

    kpis = [
        ("Total Requests", load["total_requests"]),
        ("OK / Failed", f"{load['successful_requests']} / {load['failed_requests']}"),
        ("Error Rate %", f"{load['error_rate_pct']}%"),
        ("RPS", load["requests_per_second"]),
        ("Min (ms)", load["latency"]["min_ms"]),
        ("Avg (ms)", load["latency"]["avg_ms"]),
        ("P50 (ms)", load["latency"]["p50_ms"]),
        ("P95 (ms)", load["latency"]["p95_ms"]),
        ("Max (ms)", load["latency"]["max_ms"]),
    ]
    for ci, (k, v) in enumerate(kpis, start=1):
        ws.cell(row=3, column=ci, value=k).fill = PatternFill("solid", fgColor=ICE)
        ws.cell(row=3, column=ci).font = Font(size=9, bold=True, color="475569")
        ws.cell(row=3, column=ci).alignment = Alignment(horizontal="center")
        ws.cell(row=3, column=ci).border = BORDER
        ws.cell(row=4, column=ci, value=v).font = Font(size=11, bold=True, color=DARK)
        ws.cell(row=4, column=ci).alignment = Alignment(horizontal="center")
        ws.cell(row=4, column=ci).border = BORDER

    ep_hdrs = ["Endpoint", "Requests", "RPS", "Errors", "Error %", "Min (ms)", "Avg (ms)", "P95 (ms)", "Max (ms)"]
    for ci, h in enumerate(ep_hdrs, start=1):
        ws.cell(row=6, column=ci, value=h)
    _header(ws, 6, len(ep_hdrs), bg=EMERALD_DARK)
    for i, ep in enumerate(load["endpoints"], start=7):
        vals = [ep["endpoint"], ep["requests"], ep["rps"], ep["errors"], ep["error_rate_pct"], ep["min_ms"], ep["avg_ms"], ep["p95_ms"], ep["max_ms"]]
        for ci, v in enumerate(vals, start=1):
            cell = ws.cell(row=i, column=ci, value=v)
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="left" if ci == 1 else "center")

    ts_start = 7 + len(load["endpoints"]) + 2
    for ci, h in enumerate(["Window", "Requests", "RPS", "OK", "Errors", "Avg (ms)", "P95 (ms)"], start=1):
        ws.cell(row=ts_start, column=ci, value=h)
    _header(ws, ts_start, 7, bg=SLATE)
    for idx, b in enumerate(load["timeseries_5s"], start=1):
        vals = [b["window"], b["requests"], b["rps"], b["ok"], b["errors"], b["avg_ms"], b["p95_ms"]]
        for ci, v in enumerate(vals, start=1):
            cell = ws.cell(row=ts_start + idx, column=ci, value=v)
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="center")

    lc = LineChart()
    lc.title = "RPS Over Time"
    lc.add_data(Reference(ws, min_col=3, min_row=ts_start, max_row=ts_start + len(load["timeseries_5s"])), titles_from_data=True)
    lc.set_categories(Reference(ws, min_col=1, min_row=ts_start + 1, max_row=ts_start + len(load["timeseries_5s"])))
    lc.series[0].graphicalProperties.line.solidFill = EMERALD
    ws.add_chart(lc, f"I{ts_start}")

    for idx, w in enumerate([38, 13, 11, 13, 11, 12, 12, 12, 12], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    _add_cases_sheet(wb, "SLA Checks", f"Baseline Load & Endpoint SLA Checks ({len(load_checks)} Checks)", load_checks)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def _build_load_checks(load: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Derives 15 objective baseline-load and endpoint availability checks directly from load JSON."""
    vus = load["virtual_users"]
    target_s = load["duration_target_sec"]
    actual_s = load["duration_actual_sec"]
    total_req = load["total_requests"]
    ok_req = load["successful_requests"]
    fail_req = load["failed_requests"]
    err_pct = load["error_rate_pct"]
    rps = load["requests_per_second"]
    lat = load["latency"]
    windows = load.get("timeseries_5s", [])

    def chk(cid: str, module: str, title: str, expected: str, actual: str, ok: bool, ms: float = 0.0) -> Dict[str, Any]:
        return {
            "id": cid,
            "category": "Baseline / Load Testing",
            "module": module,
            "title": title,
            "expected": expected,
            "actual": actual,
            "status": "PASS" if ok else "FAIL",
            "duration_ms": round(ms, 2),
        }

    checks: List[Dict[str, Any]] = [
        chk("LD-001", "Load Runner", "Concurrent virtual users sustained", ">= 300 VUs", f"{vus} VUs", vus >= 300),
        chk("LD-002", "Load Runner", "Sustained load test duration met", f">= {target_s}s", f"{actual_s}s", actual_s >= target_s),
        chk("LD-003", "Throughput", "Total HTTP requests executed", "> 0 requests", f"{total_req:,} requests", total_req > 0),
        chk("LD-004", "Reliability", "Zero failed HTTP requests across run", "0 errors (0.00%)", f"{fail_req} errors ({err_pct:.2f}%)", fail_req == 0 and ok_req == total_req),
        chk("LD-005", "Throughput", "Sustained requests-per-second > 0", "> 0 req/sec", f"{rps} req/sec", rps > 0),
        chk("LD-006", "Latency", "Minimum response time recorded", "> 0 ms", f"{lat['min_ms']} ms", lat["min_ms"] > 0, lat["min_ms"]),
        chk("LD-007", "Telemetry", "5-second time-series windows captured", ">= 10 windows", f"{len(windows)} windows", len(windows) >= 10),
    ]

    next_id = 8
    for ep in load.get("endpoints", [])[:4]:
        ep_name = ep["endpoint"]
        codes = ep.get("status_codes", {})
        only_200 = list(codes.keys()) == ["200"] and ep["errors"] == 0
        checks.append(
            chk(
                f"LD-{next_id:03d}",
                "Endpoint SLA",
                f"{ep_name} — 0% error rate (HTTP 200 only)",
                "HTTP 200, 0 errors",
                f"codes={codes}, errors={ep['errors']}",
                only_200,
                ep["avg_ms"],
            )
        )
        next_id += 1
        checks.append(
            chk(
                f"LD-{next_id:03d}",
                "Endpoint RPS",
                f"{ep_name} — active throughput & telemetry",
                "> 0 req/sec",
                f"{ep['requests']} req · {ep['rps']} req/s · P95 {ep['p95_ms']}ms",
                ep["requests"] > 0 and ep["rps"] > 0,
                ep["p95_ms"],
            )
        )
        next_id += 1

    return checks


def _count_pass_fail(items: List[Dict[str, Any]]) -> Tuple[int, int, int]:
    total = len(items)
    passed = sum(1 for c in items if str(c.get("status", "")).upper() == "PASS")
    return total, passed, total - passed


def _status_badge(failed: int) -> str:
    return "✅ PASS" if failed == 0 else "❌ FAIL"


def _pass_rate_badge(total: int, passed: int, failed: int) -> str:
    if total == 0:
        return "—"
    pct = round((passed / total) * 100.0)
    return f"✅<br>{pct}%" if failed == 0 else f"❌<br>{pct}%"


def _md_cases_table(cases: List[Dict[str, Any]]) -> str:
    rows = [
        "| ID | Module | Test Case | Expected | Status | ms |",
        "|---|---|---|---|---|---:|",
    ]
    for c in cases:
        title = str(c.get("title", "")).replace("|", "/")
        exp = str(c.get("expected", "")).replace("|", "/")
        badge = "✅ PASS" if str(c.get("status", "")).upper() == "PASS" else "❌ FAIL"
        rows.append(f"| `{c.get('id')}` | {c.get('module')} | {title} | {exp} | {badge} | {c.get('duration_ms', 0)} |")
    return "\n".join(rows)


def main() -> None:
    master = json.loads((REPORTS_DIR / "master_suite_results.json").read_text(encoding="utf-8"))
    selenium = json.loads((REPORTS_DIR / "selenium_results.json").read_text(encoding="utf-8"))
    mobile = json.loads((REPORTS_DIR / "mobile_appium_results.json").read_text(encoding="utf-8"))
    load = json.loads((REPORTS_DIR / "load_test_results.json").read_text(encoding="utf-8"))

    cases_1a = [c for c in master["cases"] if c.get("category") in BACKEND_CATS]
    cases_1b = [c for c in master["cases"] if c.get("category") in UIUX_CATS]
    load_checks = _build_load_checks(load)

    t1a, p1a, f1a = _count_pass_fail(cases_1a)
    t1b, p1b, f1b = _count_pass_fail(cases_1b)
    t2, p2, f2 = _count_pass_fail(selenium["cases"])
    t3, p3, f3 = _count_pass_fail(mobile["cases"])
    t4, p4, f4 = _count_pass_fail(load_checks)

    grand_total = t1a + t1b + t2 + t3 + t4
    grand_pass = p1a + p1b + p2 + p3 + p4
    grand_fail = f1a + f1b + f2 + f3 + f4

    report_rows: List[Tuple[int, str, str, str, int, int, int]] = [
        (1, "Master Consolidated QA Report", "1-RechargeMe-Master-QA-Report", "RechargeMe_Master_QA_Report.xlsx", grand_total, grand_pass, grand_fail),
        (2, "Web Selenium E2E Analysis Report", "2-RechargeMe-Web-E2E-Report", "RechargeMe_Web_E2E_Analysis_Report.xlsx", t2, p2, f2),
        (3, "Mobile Appium & API E2E Report", "3-RechargeMe-Mobile-Appium-Report", "RechargeMe_Mobile_Appium_Report.xlsx", t3, p3, f3),
        (4, "Baseline Load Test Report (300 VUs · 60s)", "4-RechargeMe-Baseline-Load-Report", "RechargeMe_Baseline_Load_Report.xlsx", t4, p4, f4),
    ]

    by_cat = master["by_category"]
    category_rows: List[Tuple[str, int, int, int]] = [
        ("Unit Testing", by_cat["Unit Testing"]["total"], by_cat["Unit Testing"]["pass"], by_cat["Unit Testing"]["fail"]),
        ("Validation & Security", by_cat["Validation Testing"]["total"], by_cat["Validation Testing"]["pass"], by_cat["Validation Testing"]["fail"]),
        ("Functional Testing", by_cat["Functional Testing"]["total"], by_cat["Functional Testing"]["pass"], by_cat["Functional Testing"]["fail"]),
        ("UI/UX Testing", by_cat["UI/UX Testing"]["total"], by_cat["UI/UX Testing"]["pass"], by_cat["UI/UX Testing"]["fail"]),
        ("Deployment Readiness", by_cat["Deployment Testing"]["total"], by_cat["Deployment Testing"]["pass"], by_cat["Deployment Testing"]["fail"]),
        ("Web E2E (Selenium Chrome)", t2, p2, f2),
        ("Mobile Appium & API E2E", t3, p3, f3),
        (f"Baseline / Load Testing ({load['virtual_users']} VUs · {load['duration_target_sec']}s)", t4, p4, f4),
        ("Total Live Executed", grand_total, grand_pass, grand_fail),
    ]

    suite_rows: List[Tuple[str, int, int, int]] = [
        ("Backend, Security & API (FastAPI + PyMongo)", t1a, p1a, f1a),
        ("Frontend UI/UX & Component Contracts", t1b, p1b, f1b),
        ("Web E2E (Selenium Chrome)", t2, p2, f2),
        ("Mobile E2E & Appium (Node.js)", t3, p3, f3),
        (f"Load Test ({load['virtual_users']} VUs / {load['duration_target_sec']}s)", t4, p4, f4),
    ]

    # Clean old renamed web workbook if present
    old_web_xlsx = ARTIFACTS_DIR / "2-web-e2e" / "RechargeMe_Web_E2E_Report.xlsx"
    if old_web_xlsx.exists():
        old_web_xlsx.unlink()

    # Write 4 standalone Excel deliverables
    _write_master_xlsx(
        ARTIFACTS_DIR / "1-master/RechargeMe_Master_QA_Report.xlsx",
        report_rows,
        category_rows,
        suite_rows,
        cases_1a,
        cases_1b,
        selenium["cases"],
        mobile["cases"],
        load_checks,
    )
    _write_case_xlsx(
        ARTIFACTS_DIR / "2-web-e2e/RechargeMe_Web_E2E_Analysis_Report.xlsx",
        f"RechargeMe Web Selenium E2E Analysis ({p2}/{t2} Passed)",
        selenium["cases"],
    )
    _write_case_xlsx(
        ARTIFACTS_DIR / "3-mobile-appium/RechargeMe_Mobile_Appium_Report.xlsx",
        f"RechargeMe Mobile Appium & API E2E ({p3}/{t3} Passed)",
        mobile["cases"],
    )
    _write_load_xlsx(
        ARTIFACTS_DIR / "4-load/RechargeMe_Baseline_Load_Report.xlsx",
        load,
        load_checks,
    )

    # Copy raw JSONs into each artifact folder
    for folder, fname in [
        ("1-master", "master_suite_results.json"),
        ("2-web-e2e", "selenium_results.json"),
        ("3-mobile-appium", "mobile_appium_results.json"),
        ("4-load", "load_test_results.json"),
    ]:
        (ARTIFACTS_DIR / folder / fname).write_bytes((REPORTS_DIR / fname).read_bytes())

    lat = load["latency"]
    succ_rate = round((load["successful_requests"] / load["total_requests"]) * 100.0, 2) if load["total_requests"] else 0.0
    deploy_badge = "🟢 DEPLOYABLE (READY)" if grand_fail == 0 else "🟡 REVIEW REQUIRED"

    lines: List[str] = [
        "## RechargeMe — Automated QA & 4 Separate Deliverable Reports",
        "",
        f"**Deployable Status:** {deploy_badge} &nbsp;|&nbsp; **Executed:** `{time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}` &nbsp;|&nbsp; **Total Executed:** `{grand_pass}/{grand_total} Passed`",
        "",
        "### 4 Separate Reports Generated (Downloadable Individually Below in Artifacts)",
        "",
        "| # | Report Name | Artifact / File | Total | Passed | Failed | Pass Rate |",
        "|---:|---|---|---:|---:|---:|---:|",
    ]
    for num, name, art, fname, tot, pas, fail in report_rows:
        lines.append(
            f"| **{num}** | **{name}** | `{art}`<br>( `{fname}` ) | {tot} | {pas} | {fail} | {_pass_rate_badge(tot, pas, fail)} |"
        )

    lines.extend([
        "",
        "### Category Breakdown",
        "",
        "| Test Category | Total | Passed | Failed | Status |",
        "|---|---:|---:|---:|---|",
    ])
    for cat, tot, pas, fail in category_rows:
        if cat == "Total Live Executed":
            pct = round((pas / tot) * 100.0) if tot else 0
            st = f"{'✅' if fail == 0 else '❌'} {pct}% PASS"
            lines.append(f"| **{cat}** | **{tot}** | **{pas}** | **{fail}** | **{st}** |")
        else:
            lines.append(f"| {cat} | {tot} | {pas} | {fail} | {_status_badge(fail)} |")

    lines.extend([
        "",
        "### Suite Breakdown",
        "",
        "| Automated Suite | Total | Passed | Failed | Status |",
        "|---|---:|---:|---:|---|",
    ])
    for sname, tot, pas, fail in suite_rows:
        lines.append(f"| {sname} | {tot} | {pas} | {fail} | {_status_badge(fail)} |")

    lines.extend([
        "",
        f"### Baseline / Load Test Telemetry ({load['virtual_users']} Concurrent VUs · {load['duration_target_sec']}s)",
        "",
        "| Metric | Result |",
        "|---|---|",
        f"| Total HTTP Requests | {load['total_requests']:,} |",
        f"| Duration | {load['duration_actual_sec']:.2f}s |",
        f"| Throughput (RPS) | {load['requests_per_second']:.2f} req/sec |",
        f"| Response Times (Min / Avg / P50 / P95 / Max) | `{lat['min_ms']:.1f}ms` / `{lat['avg_ms']:.1f}ms` / `{lat['p50_ms']:.1f}ms` / `{lat['p95_ms']:.1f}ms` / `{lat['max_ms']:.1f}ms` |",
        f"| Success / Error Rate | {succ_rate:.2f}% ({load['failed_requests']} errors, {load['error_rate_pct']:.2f}%) |",
        "",
        "<details>",
        f"<summary><strong>Report 1A — Core Backend, Security & API Cases ({p1a}/{t1a} Passed)</strong></summary>",
        "",
        _md_cases_table(cases_1a),
        "",
        "> Included in artifact **`1-RechargeMe-Master-QA-Report`** (`RechargeMe_Master_QA_Report.xlsx`).",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 1B — Frontend UI/UX & Component Contracts ({p1b}/{t1b} Passed)</strong></summary>",
        "",
        _md_cases_table(cases_1b),
        "",
        "> Included in artifact **`1-RechargeMe-Master-QA-Report`** (`RechargeMe_Master_QA_Report.xlsx`).",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 2 — Selenium Headless Chrome Web E2E & UI/UX Cases ({p2}/{t2} Passed)</strong></summary>",
        "",
        _md_cases_table(selenium["cases"]),
        "",
        "> Download Excel + Chrome proof screenshots from artifact **`2-RechargeMe-Web-E2E-Report`** (`RechargeMe_Web_E2E_Analysis_Report.xlsx`).",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 3 — Mobile Appium & API E2E Cases ({p3}/{t3} Passed)</strong></summary>",
        "",
        "> *Note: Executes Node.js Appium spec syntax/config checks plus the live Mobile REST API E2E journey on Ubuntu CI (no Android emulator attached on runner).*",
        "",
        _md_cases_table(mobile["cases"]),
        "",
        "> Download Excel report from artifact **`3-RechargeMe-Mobile-Appium-Report`** (`RechargeMe_Mobile_Appium_Report.xlsx`).",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 4 — Baseline Load & Endpoint SLA Checks ({load['virtual_users']} VUs · {load['duration_target_sec']}s) ({p4}/{t4} Passed)</strong></summary>",
        "",
        _md_cases_table(load_checks),
        "",
        "#### Per-Endpoint Breakdown",
        "",
        "| Endpoint | Requests | RPS | Error % | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for ep in load["endpoints"]:
        lines.append(
            f"| `{ep['endpoint']}` | {ep['requests']} | {ep['rps']} | {ep['error_rate_pct']}% | {ep['min_ms']} | {ep['avg_ms']} | {ep['p95_ms']} | {ep['max_ms']} |"
        )
    lines.extend([
        "",
        "> Download full 5-second time-series Excel chart report from artifact **`4-RechargeMe-Baseline-Load-Report`** (`RechargeMe_Baseline_Load_Report.xlsx`).",
        "</details>",
        "",
    ])

    md_text = "\n".join(lines)
    (REPORTS_DIR / "ci_step_summary.md").write_text(md_text, encoding="utf-8")

    gh_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if gh_summary:
        with open(gh_summary, "a", encoding="utf-8") as f:
            f.write(md_text + "\n")
        print(f"Appended 4-table summary + 5 collapsible reports to GITHUB_STEP_SUMMARY ({gh_summary})")
    else:
        print(f"Wrote local preview summary ({len(md_text.encode('utf-8'))} bytes) to {REPORTS_DIR / 'ci_step_summary.md'}")


if __name__ == "__main__":
    main()
