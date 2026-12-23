"""Generates testing/load/reports/Baseline_Load_100VU_Report.xlsx from load_test_results.json."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_JSON = REPO_ROOT / "testing" / "reports" / "load_test_results.json"
DEFAULT_XLSX = REPO_ROOT / "testing" / "load" / "reports" / "Baseline_Load_100VU_Report.xlsx"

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


def _header(ws, row: int, cols: int, bg: str = DARK) -> None:
    for c in range(1, cols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = PatternFill("solid", fgColor=bg)
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row].height = 22


def build_load_checks(load: Dict[str, Any]) -> List[Dict[str, Any]]:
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

    def chk(cid: str, mod: str, title: str, exp: str, act: str, ok: bool, ms: float = 0.0) -> Dict[str, Any]:
        return {
            "id": cid,
            "module": mod,
            "title": title,
            "expected": exp,
            "actual": act,
            "status": "PASS" if ok else "FAIL",
            "ms": round(ms, 2),
        }

    checks = [
        chk("LD-001", "Concurrency", "Target virtual users reached", f">= {vus} VUs", f"{vus} VUs", vus >= 100),
        chk("LD-002", "Duration", "Sustained load duration met", f">= {target_s}s", f"{actual_s}s", actual_s >= target_s),
        chk("LD-003", "Throughput", "Total HTTP requests executed", "> 0 req", f"{total_req:,} req", total_req > 0),
        chk("LD-004", "Reliability", "Zero failed HTTP requests", "0 errors (0.00%)", f"{fail_req} errors ({err_pct:.2f}%)", fail_req == 0 and ok_req == total_req),
        chk("LD-005", "Throughput", "Sustained RPS > 0", "> 0 req/sec", f"{rps} req/sec", rps > 0),
        chk("LD-006", "Latency", "Min response time captured", "> 0 ms", f"{lat['min_ms']} ms", lat["min_ms"] > 0, lat["min_ms"]),
        chk("LD-007", "Telemetry", "5-second telemetry windows captured", ">= 10 windows", f"{len(windows)} windows", len(windows) >= 10),
    ]
    nid = 8
    for ep in load.get("endpoints", [])[:4]:
        codes = ep.get("status_codes", {})
        only_200 = list(codes.keys()) == ["200"] and ep["errors"] == 0
        checks.append(chk(f"LD-{nid:03d}", "Endpoint SLA", f"{ep['endpoint']} — HTTP 200 & 0 errors", "HTTP 200, 0 err", f"codes={codes}, err={ep['errors']}", only_200, ep["avg_ms"]))
        nid += 1
        checks.append(chk(f"LD-{nid:03d}", "Endpoint RPS", f"{ep['endpoint']} — active throughput", "> 0 req/sec", f"{ep['requests']} req · {ep['rps']} req/s · P95 {ep['p95_ms']}ms", ep["requests"] > 0 and ep["rps"] > 0, ep["p95_ms"]))
        nid += 1
    return checks


def generate(json_path: Path = DEFAULT_JSON, xlsx_path: Path = DEFAULT_XLSX) -> Path:
    load = json.loads(json_path.read_text(encoding="utf-8"))
    checks = build_load_checks(load)

    wb = Workbook()
    ws = wb.active
    ws.title = "Executive Summary"
    ws.merge_cells("A1:I1")
    ws["A1"].value = f"RechargeMe Baseline Load Test — {load['virtual_users']} VUs × {load['duration_target_sec']}s"
    ws["A1"].fill = PatternFill("solid", fgColor=DARK)
    ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    kpis = [
        ("Virtual Users", load["virtual_users"]),
        ("Duration (s)", load["duration_actual_sec"]),
        ("Total Requests", load["total_requests"]),
        ("OK / Failed", f"{load['successful_requests']} / {load['failed_requests']}"),
        ("Error %", f"{load['error_rate_pct']}%"),
        ("RPS", load["requests_per_second"]),
        ("Min (ms)", load["latency"]["min_ms"]),
        ("Avg (ms)", load["latency"]["avg_ms"]),
        ("Max (ms)", load["latency"]["max_ms"]),
    ]
    for ci, (k, v) in enumerate(kpis, start=1):
        kc = ws.cell(row=3, column=ci, value=k)
        kc.fill = PatternFill("solid", fgColor=ICE)
        kc.font = Font(size=9, bold=True, color="475569")
        kc.alignment = Alignment(horizontal="center")
        kc.border = BORDER
        vc = ws.cell(row=4, column=ci, value=v)
        vc.font = Font(size=11, bold=True, color=DARK)
        vc.alignment = Alignment(horizontal="center")
        vc.border = BORDER

    ws.cell(row=6, column=1, value="Endpoint Performance Breakdown").font = Font(bold=True, size=11, color=DARK)
    ep_hdrs = ["Endpoint", "Requests", "RPS", "Errors", "Error %", "Min (ms)", "Avg (ms)", "P95 (ms)", "Max (ms)"]
    for ci, h in enumerate(ep_hdrs, start=1):
        ws.cell(row=7, column=ci, value=h)
    _header(ws, 7, len(ep_hdrs), bg=EMERALD_DARK)
    for i, ep in enumerate(load["endpoints"], start=8):
        vals = [ep["endpoint"], ep["requests"], ep["rps"], ep["errors"], ep["error_rate_pct"], ep["min_ms"], ep["avg_ms"], ep["p95_ms"], ep["max_ms"]]
        for ci, v in enumerate(vals, start=1):
            c = ws.cell(row=i, column=ci, value=v)
            c.border = BORDER
            c.alignment = Alignment(horizontal="left" if ci == 1 else "center")

    ts_start = 8 + len(load["endpoints"]) + 2
    ws.cell(row=ts_start - 1, column=1, value="5-Second Time-Series Telemetry").font = Font(bold=True, size=11, color=DARK)
    for ci, h in enumerate(["Window", "Requests", "RPS", "OK", "Errors", "Avg (ms)", "P95 (ms)"], start=1):
        ws.cell(row=ts_start, column=ci, value=h)
    _header(ws, ts_start, 7, bg=SLATE)
    for idx, b in enumerate(load["timeseries_5s"], start=1):
        for ci, v in enumerate([b["window"], b["requests"], b["rps"], b["ok"], b["errors"], b["avg_ms"], b["p95_ms"]], start=1):
            c = ws.cell(row=ts_start + idx, column=ci, value=v)
            c.border = BORDER
            c.alignment = Alignment(horizontal="center")

    lc = LineChart()
    lc.title = f"Throughput (RPS) — {load['virtual_users']} VUs"
    lc.add_data(Reference(ws, min_col=3, min_row=ts_start, max_row=ts_start + len(load["timeseries_5s"])), titles_from_data=True)
    lc.set_categories(Reference(ws, min_col=1, min_row=ts_start + 1, max_row=ts_start + len(load["timeseries_5s"])))
    lc.series[0].graphicalProperties.line.solidFill = EMERALD
    ws.add_chart(lc, f"A{ts_start + len(load['timeseries_5s']) + 2}")

    bc = BarChart()
    bc.title = "Avg vs P95 Latency (ms) by Endpoint"
    bc.add_data(Reference(ws, min_col=7, max_col=8, min_row=7, max_row=7 + len(load["endpoints"])), titles_from_data=True)
    bc.set_categories(Reference(ws, min_col=1, min_row=8, max_row=7 + len(load["endpoints"])))
    ws.add_chart(bc, f"F{ts_start + len(load['timeseries_5s']) + 2}")

    for idx, w in enumerate([38, 14, 13, 13, 11, 12, 12, 12, 12], start=1):
        ws.column_dimensions[get_column_letter(idx)].width = w

    # Sheet 2: SLA Checks
    ws2 = wb.create_sheet("SLA Checks")
    ws2.merge_cells("A1:G1")
    ws2["A1"].value = f"Baseline Load Test SLA Checks ({sum(1 for c in checks if c['status']=='PASS')}/{len(checks)} Passed)"
    ws2["A1"].fill = PatternFill("solid", fgColor=DARK)
    ws2["A1"].font = Font(bold=True, size=13, color="FFFFFF")
    ws2["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[1].height = 26
    for ci, h in enumerate(["ID", "Module", "Check", "Expected", "Actual", "Status", "ms"], start=1):
        ws2.cell(row=2, column=ci, value=h)
    _header(ws2, 2, 7, bg=EMERALD_DARK)
    for i, c in enumerate(checks, start=3):
        vals = [c["id"], c["module"], c["title"], c["expected"], c["actual"], c["status"], c["ms"]]
        for ci, v in enumerate(vals, start=1):
            cell = ws2.cell(row=i, column=ci, value=v)
            cell.border = BORDER
            cell.font = Font(size=9, bold=(ci in (1, 6)))
            cell.alignment = Alignment(horizontal="center" if ci in (1, 6, 7) else "left", vertical="center", wrap_text=True)
        ws2.cell(row=i, column=6).fill = PatternFill("solid", fgColor=EMERALD_SOFT if c["status"] == "PASS" else ROSE_SOFT)
        ws2.cell(row=i, column=6).font = Font(size=9, bold=True, color=EMERALD_DARK if c["status"] == "PASS" else ROSE)
    for idx, w in enumerate([10, 16, 44, 22, 36, 10, 10], start=1):
        ws2.column_dimensions[get_column_letter(idx)].width = w

    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(xlsx_path)
    return xlsx_path


if __name__ == "__main__":
    import sys

    jp = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_JSON
    xp = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_XLSX
    out = generate(jp, xp)
    print(f"Generated load Excel report: {out}")
