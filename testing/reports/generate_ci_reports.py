"""Generates the 4 individual Excel reports for GitHub Actions artifacts AND writes
collapsible <details><summary> Markdown tables straight to $GITHUB_STEP_SUMMARY.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

REPO_ROOT = Path(__file__).resolve().parents[2]
REPORTS_DIR = REPO_ROOT / "testing" / "reports"
ARTIFACTS_DIR = REPORTS_DIR / "artifacts"

DARK = "0F172A"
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


def _header(ws, row: int, cols: int, bg: str = DARK) -> None:
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = PatternFill("solid", fgColor=bg)
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row].height = 22


def _write_case_xlsx(path: Path, title: str, cases: List[Dict[str, Any]]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Test Cases"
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
        vals = [c.get("id", ""), c.get("category", ""), c.get("module", ""), c.get("title", ""), c.get("expected", ""), c.get("actual", ""), c.get("status", "")]
        for ci, v in enumerate(vals, start=1):
            cell = ws.cell(row=i, column=ci, value=str(v))
            cell.border = BORDER
            cell.font = Font(name="Calibri", size=9, bold=(ci == 1))
            cell.alignment = Alignment(horizontal="center" if ci in (1, 7) else "left", vertical="center", wrap_text=True)
        st = str(c.get("status", "")).upper()
        ws.cell(row=i, column=7).fill = PatternFill("solid", fgColor=EMERALD_SOFT if st == "PASS" else ROSE_SOFT)
        ws.cell(row=i, column=7).font = Font(name="Calibri", size=9, bold=True, color=EMERALD_DARK if st == "PASS" else ROSE)
    ws.freeze_panes = "A3"
    ws.auto_filter.ref = f"A2:G{len(cases) + 2}"
    for idx, w in enumerate([10, 20, 22, 42, 22, 34, 10], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def _write_load_xlsx(path: Path, load: Dict[str, Any]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Baseline Load (300 VU)"
    ws.merge_cells("A1:H1")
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
    _header(ws, ts_start, 7, bg="1E293B")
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

    for idx, w in enumerate([36, 13, 11, 13, 11, 12, 12, 12, 12], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def _md_cases_table(cases: List[Dict[str, Any]], max_rows: int = 80) -> str:
    rows = [
        "| ID | Module | Test Case | Expected | Status | ms |",
        "|---|---|---|---|---|---:|",
    ]
    for c in cases[:max_rows]:
        title = str(c.get("title", "")).replace("|", "/")
        exp = str(c.get("expected", "")).replace("|", "/")
        badge = "✅ PASS" if c.get("status") == "PASS" else "❌ FAIL"
        rows.append(f"| `{c.get('id')}` | {c.get('module')} | {title} | {exp} | {badge} | {c.get('duration_ms', 0)} |")
    if len(cases) > max_rows:
        rows.append(f"| … | *+{len(cases) - max_rows} more cases in downloadable Excel artifact* | | | | |")
    return "\n".join(rows)


def main() -> None:
    master = json.loads((REPORTS_DIR / "master_suite_results.json").read_text(encoding="utf-8"))
    selenium = json.loads((REPORTS_DIR / "selenium_results.json").read_text(encoding="utf-8"))
    mobile = json.loads((REPORTS_DIR / "mobile_appium_results.json").read_text(encoding="utf-8"))
    load = json.loads((REPORTS_DIR / "load_test_results.json").read_text(encoding="utf-8"))

    # Individual artifact Excel workbooks
    _write_case_xlsx(ARTIFACTS_DIR / "1-master/RechargeMe_Master_QA_Report.xlsx", f"RechargeMe Master QA Suite ({master['passed']}/{master['total']} Passed)", master["cases"])
    _write_case_xlsx(ARTIFACTS_DIR / "2-web-e2e/RechargeMe_Web_E2E_Report.xlsx", f"RechargeMe Selenium Web E2E ({selenium['passed']}/{selenium['total']} Passed)", selenium["cases"])
    _write_case_xlsx(ARTIFACTS_DIR / "3-mobile-appium/RechargeMe_Mobile_Appium_Report.xlsx", f"RechargeMe Mobile Appium & API E2E ({mobile['passed']}/{mobile['total']} Passed)", mobile["cases"])
    _write_load_xlsx(ARTIFACTS_DIR / "4-load/RechargeMe_Baseline_Load_Report.xlsx", load)

    # Copy JSONs into each artifact folder
    for folder, fname in [
        ("1-master", "master_suite_results.json"),
        ("2-web-e2e", "selenium_results.json"),
        ("3-mobile-appium", "mobile_appium_results.json"),
        ("4-load", "load_test_results.json"),
    ]:
        (ARTIFACTS_DIR / folder / fname).write_bytes((REPORTS_DIR / fname).read_bytes())

    # Build rich GitHub Actions Step Summary with collapsible <details> tables
    all_passed = (
        master["failed"] == 0
        and selenium["failed"] == 0
        and mobile["failed"] == 0
    )
    deploy_badge = "🟢 DEPLOYABLE (READY)" if all_passed else "🟡 REVIEW REQUIRED"
    total_cases = master["total"] + selenium["total"] + mobile["total"]
    total_pass = master["passed"] + selenium["passed"] + mobile["passed"]

    summary_lines = [
        "# ⚡ RechargeMe — Automated QA, E2E & Load Testing Summary",
        "",
        f"**Deployable Status:** {deploy_badge} &nbsp;|&nbsp; **Executed:** `{time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}` &nbsp;|&nbsp; **Total Cases:** `{total_pass}/{total_cases} Passed`",
        "",
        "| Suite / Report | Total | Passed | Failed | Key Metric | Status |",
        "|---|---:|---:|---:|---|---|",
        f"| **Report 1 — Master QA Suite** (Unit, Validation, Functional, UI/UX, Deployment) | {master['total']} | {master['passed']} | {master['failed']} | `{master['pass_rate_pct']}%` | {'✅ PASS' if master['failed'] == 0 else '❌ FAIL'} |",
        f"| **Report 2 — Selenium Headless Chrome Web E2E** | {selenium['total']} | {selenium['passed']} | {selenium['failed']} | `{selenium['pass_rate_pct']}%` | {'✅ PASS' if selenium['failed'] == 0 else '❌ FAIL'} |",
        f"| **Report 3 — Mobile Appium Suite & API E2E** *(Node.js specs + live API)* | {mobile['total']} | {mobile['passed']} | {mobile['failed']} | `{mobile['pass_rate_pct']}%` | {'✅ PASS' if mobile['failed'] == 0 else '❌ FAIL'} |",
        f"| **Report 4 — Baseline Load Test** (`{load['virtual_users']} VUs · {load['duration_actual_sec']}s`) | {load['total_requests']} req | {load['successful_requests']} | {load['failed_requests']} | `{load['requests_per_second']} req/s` · Avg `{load['latency']['avg_ms']}ms` | {'✅ PASS' if load['error_rate_pct'] < 5.0 else '⚠️ REVIEW'} |",
        "",
        "### Report 1 Category Breakdown",
        "",
        "| Category | Total | Passed | Failed | Pass Rate |",
        "|---|---:|---:|---:|---:|",
    ]
    for cat, st in master["by_category"].items():
        rate = round((st["pass"] / st["total"]) * 100.0, 2) if st["total"] else 0.0
        summary_lines.append(f"| {cat} | {st['total']} | {st['pass']} | {st['fail']} | `{rate}%` |")

    summary_lines.extend([
        "",
        "<details>",
        f"<summary><strong>Report 1 - Master QA Suite ({master['passed']}/{master['total']} Passed)</strong></summary>",
        "",
        _md_cases_table(master["cases"], max_rows=100),
        "",
        "> Full Excel report with all 359+ rows & charts is attached as artifact **`1-RechargeMe-Master-QA-Report`**.",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 2 - Selenium Headless Chrome Web E2E & UI/UX Cases ({selenium['passed']}/{selenium['total']} Passed)</strong></summary>",
        "",
        _md_cases_table(selenium["cases"], max_rows=100),
        "",
        "> Download Excel + Chrome proof screenshots from artifact **`2-RechargeMe-Web-E2E-Report`**.",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 3 - Mobile Appium & API E2E Cases ({mobile['passed']}/{mobile['total']} Passed)</strong></summary>",
        "",
        "> *Note: Runs Appium Node.js spec syntax/config checks plus live Mobile REST API E2E journey on Ubuntu CI (no Android emulator attached on runner).*",
        "",
        _md_cases_table(mobile["cases"], max_rows=100),
        "",
        "> Download Excel report from artifact **`3-RechargeMe-Mobile-Appium-Report`**.",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 4 - Baseline Load & Endpoint SLA Checks ({load['virtual_users']} VUs · {load['duration_target_sec']}s) — {load['requests_per_second']} req/s, {load['error_rate_pct']}% err</strong></summary>",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Virtual Users | **{load['virtual_users']}** |",
        f"| Duration | **{load['duration_actual_sec']}s** |",
        f"| Total Requests | **{load['total_requests']}** (`{load['successful_requests']}` OK / `{load['failed_requests']}` Failed) |",
        f"| Error Rate | **{load['error_rate_pct']}%** |",
        f"| Requests per Second (RPS) | **{load['requests_per_second']} req/sec** |",
        f"| Min / P50 / Avg | **{load['latency']['min_ms']} ms** / **{load['latency']['p50_ms']} ms** / **{load['latency']['avg_ms']} ms** |",
        f"| P95 / P99 / Max | **{load['latency']['p95_ms']} ms** / **{load['latency']['p99_ms']} ms** / **{load['latency']['max_ms']} ms** |",
        "",
        "| Endpoint | Requests | RPS | Error % | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for ep in load["endpoints"]:
        summary_lines.append(
            f"| `{ep['endpoint']}` | {ep['requests']} | {ep['rps']} | {ep['error_rate_pct']}% | {ep['min_ms']} | {ep['avg_ms']} | {ep['p95_ms']} | {ep['max_ms']} |"
        )
    summary_lines.extend([
        "",
        "> Download full 5-second time-series Excel chart report from artifact **`4-RechargeMe-Baseline-Load-Report`**.",
        "</details>",
        "",
    ])

    md_text = "\n".join(summary_lines)
    (REPORTS_DIR / "ci_step_summary.md").write_text(md_text, encoding="utf-8")

    gh_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if gh_summary:
        with open(gh_summary, "a", encoding="utf-8") as f:
            f.write(md_text + "\n")
        print(f"Appended summary tables to GITHUB_STEP_SUMMARY ({gh_summary})")
    else:
        print(f"Wrote local preview summary to {REPORTS_DIR / 'ci_step_summary.md'}")


if __name__ == "__main__":
    main()
