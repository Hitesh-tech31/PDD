"""Writes the 4-Report unified GitHub Actions Step Summary (4 overview tables +
4 collapsible report tables — strictly 1 table per report).
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[1]
SEL_JSON = REPO_ROOT / "selenium-tests" / "reports" / "selenium_results.json"
APP_JSON = REPO_ROOT / "appium-tests" / "reports" / "appium_results.json"
SEC_JSON = REPO_ROOT / "Vulnerability Test Results" / "security_results.json"
LOAD_JSON = REPO_ROOT / "testing" / "reports" / "load_test_results.json"
PREVIEW_MD = REPO_ROOT / "security-audit" / "ci_4report_summary.md"


def _load_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _cases_table(cases: List[Dict[str, Any]]) -> str:
    rows = ["| ID | Module | Test Case | Expected | Status | ms |", "|---|---|---|---|---|---:|"]
    for c in cases:
        t = str(c.get("title", "")).replace("|", "/")
        e = str(c.get("expected", "")).replace("|", "/")
        b = "✅ PASS" if str(c.get("status", "")).upper() == "PASS" else "❌ FAIL"
        rows.append(f"| `{c.get('id')}` | {c.get('module')} | {t} | {e} | {b} | {c.get('duration_ms', 0)} |")
    return "\n".join(rows)


def _security_table(findings: List[Dict[str, Any]]) -> str:
    rows = ["| ID | Severity | Source | Vulnerability | File Path | Endpoint |", "|---|---|---|---|---|---|"]
    for f in findings:
        v = str(f.get("type", "")).replace("|", "/")
        fp = str(f.get("file_path", "")).replace("|", "/")
        ep = str(f.get("endpoint", "")).replace("|", "/")
        rows.append(f"| `{f.get('id')}` | **{f.get('severity')}** | {f.get('source')} | {v} | `{fp}` | `{ep}` |")
    return "\n".join(rows)


def _load_checks_table(load: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], str]:
    import sys

    sys.path.insert(0, str(REPO_ROOT / "testing" / "load"))
    from generate_load_excel import build_load_checks  # type: ignore

    checks = build_load_checks(load)
    rows = ["| ID | Module | Check | Expected | Actual | Status | ms |", "|---|---|---|---|---|---|---:|"]
    for c in checks:
        b = "✅ PASS" if c["status"] == "PASS" else "❌ FAIL"
        rows.append(f"| `{c['id']}` | {c['module']} | {c['title']} | {c['expected']} | {c['actual']} | {b} | {c['ms']} |")
    return checks, "\n".join(rows)


def main() -> None:
    sel = _load_json(SEL_JSON)
    app = _load_json(APP_JSON)
    sec = _load_json(SEC_JSON)
    load = _load_json(LOAD_JSON)

    sel_tot, sel_pass, sel_fail = sel.get("total", 0), sel.get("passed", 0), sel.get("failed", 0)
    app_tot, app_pass, app_fail = app.get("total", 0), app.get("passed", 0), app.get("failed", 0)
    sec_counts = sec.get("counts", {"Critical": 0, "High": 0, "Medium": 0, "Low": 0})
    sec_crit_gate = sec.get("critical_gate_failed", False)
    load_checks, load_tbl = _load_checks_table(load) if load else ([], "| No load data |")
    ld_tot = len(load_checks)
    ld_pass = sum(1 for c in load_checks if c["status"] == "PASS")
    ld_fail = ld_tot - ld_pass

    lat = load.get("latency", {"min_ms": 0, "avg_ms": 0, "p50_ms": 0, "p95_ms": 0, "max_ms": 0})
    req_tot = load.get("total_requests", 0)
    req_ok = load.get("successful_requests", 0)
    req_err = load.get("failed_requests", 0)
    succ_pct = round((req_ok / req_tot) * 100.0, 2) if req_tot else 0.0
    ts = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())

    lines: List[str] = [
        "## RechargeMe — Unified 4-Report QA, Security & Load Summary",
        "",
        f"**Executed At:** `{ts}` &nbsp;|&nbsp; **Security Score:** `{sec.get('score', 'N/A')}/100` &nbsp;|&nbsp; **Critical Gate:** `{'FAIL' if sec_crit_gate else 'PASS'}`",
        "",
        "### 1. 4 Separate Deliverable Reports (Downloadable in Artifacts Below)",
        "",
        "| # | Report Name | Artifact / Excel Workbook | Total | Passed / Info | Failed / Critical | Status |",
        "|---:|---|---|---:|---:|---:|---|",
        f"| **1** | **Selenium Web E2E (Node.js)** | `1-Selenium-Web-E2E-Report`<br>(`Selenium_Web_E2E_Report.xlsx`) | {sel_tot} | {sel_pass} | {sel_fail} | {'✅ PASS' if sel_fail == 0 and sel_tot >= 300 else '❌ FAIL'} |",
        f"| **2** | **Appium Mobile E2E & Contracts** | `2-Appium-Mobile-E2E-Report`<br>(`Appium_Mobile_E2E_Report.xlsx`) | {app_tot} | {app_pass} | {app_fail} | {'✅ PASS' if app_fail == 0 and app_tot >= 300 else '❌ FAIL'} |",
        f"| **3** | **Backend Security Assessment** | `3-Security-Assessment-Report`<br>(`findings.xlsx`, `endpoint-inventory.xlsx`) | {sec.get('total_findings', 0)} findings | Score {sec.get('score', 0)}/100 | {sec_counts.get('Critical', 0)} Crit | {'❌ FAIL' if sec_crit_gate else '✅ PASS (No Critical)'} |",
        f"| **4** | **Baseline Load Test (100 VUs · 60s)** | `4-Baseline-Load-100VU-Report`<br>(`Baseline_Load_100VU_Report.xlsx`) | {ld_tot} checks | {ld_pass} | {ld_fail} | {'✅ PASS' if ld_fail == 0 and ld_tot > 0 else '⚠️ REVIEW'} |",
        "",
        "### 2. Security Risk Breakdown",
        "",
        "| Severity | Code / SAST Findings | Dependency CVEs | Gate Policy |",
        "|---|---:|---:|---|",
        f"| **Critical** | {sec_counts.get('Critical', 0)} | {sec.get('cve_critical', 0)} | Fails CI |",
        f"| **High** | {sec_counts.get('High', 0)} | {sec.get('cve_high', 0)} | Report & Remediate |",
        f"| **Medium** | {sec_counts.get('Medium', 0)} | — | Report & Remediate |",
        f"| **Low** | {sec_counts.get('Low', 0)} | — | Hardening Backlog |",
        "",
        f"### 3. Baseline / Load Test Telemetry ({load.get('virtual_users', 100)} Concurrent VUs · {load.get('duration_target_sec', 60)}s)",
        "",
        "| Metric | Result |",
        "|---|---|",
        f"| Total HTTP Requests | {req_tot:,} |",
        f"| Duration | {load.get('duration_actual_sec', 0):.2f}s |",
        f"| Throughput (RPS) | {load.get('requests_per_second', 0):.2f} req/sec |",
        f"| Response Times (Min / Avg / P50 / P95 / Max) | `{lat['min_ms']:.1f}ms` / `{lat['avg_ms']:.1f}ms` / `{lat['p50_ms']:.1f}ms` / `{lat['p95_ms']:.1f}ms` / `{lat['max_ms']:.1f}ms` |",
        f"| Success / Error Rate | {succ_pct:.2f}% ({req_err} errors, {load.get('error_rate_pct', 0):.2f}%) |",
        "",
        "<details>",
        f"<summary><strong>Report 1 — Selenium WebDriver E2E Test Cases ({sel_pass}/{sel_tot} Passed)</strong></summary>",
        "",
        _cases_table(sel.get("cases", [])),
        "",
        "> Download **`1-Selenium-Web-E2E-Report`** (`Selenium_Web_E2E_Report.xlsx`).",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 2 — Appium Mobile E2E & Contract Test Cases ({app_pass}/{app_tot} Passed)</strong></summary>",
        "",
        "> *Note: Without an attached Android/iOS emulator on CI, runs Appium config/spec verification + Expo/RN source contracts + live Mobile REST API E2E.*",
        "",
        _cases_table(app.get("cases", [])),
        "",
        "> Download **`2-Appium-Mobile-E2E-Report`** (`Appium_Mobile_E2E_Report.xlsx`).",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 3 — Security Review Findings & Risk Assessment ({sec.get('score', 0)}/100 · {sec.get('total_findings', 0)} Findings)</strong></summary>",
        "",
        _security_table(sec.get("findings", [])),
        "",
        "> Download **`3-Security-Assessment-Report`** (`findings.xlsx`, `endpoint-inventory.xlsx`, `security-review.md`, `executive-summary.md`, `dependency-report.md`).",
        "</details>",
        "",
        "<details>",
        f"<summary><strong>Report 4 — Baseline Load & Endpoint SLA Checks ({load.get('virtual_users', 100)} VUs · {load.get('duration_target_sec', 60)}s) ({ld_pass}/{ld_tot} Passed)</strong></summary>",
        "",
        load_tbl,
        "",
        "> Download **`4-Baseline-Load-100VU-Report`** (`Baseline_Load_100VU_Report.xlsx`).",
        "</details>",
        "",
    ]

    md_text = "\n".join(lines)
    PREVIEW_MD.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW_MD.write_text(md_text, encoding="utf-8")
    gh_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if gh_summary:
        with open(gh_summary, "a", encoding="utf-8") as f:
            f.write(md_text + "\n")
        print(f"Published 4-report summary to GITHUB_STEP_SUMMARY ({len(md_text.encode('utf-8'))} bytes)")
    else:
        print(f"Wrote local summary preview to {PREVIEW_MD} ({len(md_text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
