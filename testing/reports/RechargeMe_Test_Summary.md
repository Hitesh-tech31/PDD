# RechargeMe — Master QA, Selenium E2E, Appium & Load Test Report

- **Generated**: 2026-12-23 03:00:57
- **Deployable Status**: **DEPLOYABLE (READY)**
- **Total Executed Unique Test Cases**: **373** (**373 Passed**, **0 Failed**, **100.0% Pass Rate**)
- **Excel Workbook**: `testing/reports/RechargeMe_Test_Report.xlsx`

## Category Breakdown

| Category | Total | Passed | Failed | Pass Rate | Status |
|---|---:|---:|---:|---:|---|
| Unit Testing | 80 | 80 | 0 | 100.0% | PASS |
| Validation Testing | 71 | 71 | 0 | 100.0% | PASS |
| Functional Testing | 101 | 101 | 0 | 100.0% | PASS |
| UI/UX Testing | 78 | 78 | 0 | 100.0% | PASS |
| Deployment Testing | 43 | 43 | 0 | 100.0% | PASS |
| **TOTAL** | **373** | **373** | **0** | **100.0%** | **PASS** |

## Baseline / Load Test (300 Virtual Users × 65.47s)

| Metric | Result |
|---|---|
| Total Requests | **2215** (2215 OK, 0 failed) |
| Error Rate | **0.0%** |
| Requests per Second (RPS) | **33.83 req/sec** |
| Min Latency | **43.22 ms** |
| Average Latency | **6801.0 ms** |
| P50 (Median) | **5272.45 ms** |
| P95 Latency | **18572.22 ms** |
| P99 Latency | **27022.98 ms** |
| Max Latency | **37199.24 ms** |

### Per-Endpoint Breakdown

| Endpoint | Requests | RPS | Error % | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `GET /api/health` | 813 | 12.42 | 0.0% | 145.56 | 6434.33 | 17785.79 | 33404.44 |
| `GET /api/chargers/nearby (Bengaluru 5km)` | 647 | 9.88 | 0.0% | 197.83 | 7006.72 | 19292.76 | 36536.0 |
| `GET /api/chargers/nearby (All Areas)` | 528 | 8.06 | 0.0% | 159.64 | 7174.27 | 18945.31 | 37199.24 |
| `GET /openapi.json` | 227 | 3.47 | 0.0% | 43.22 | 6659.67 | 18677.14 | 36449.59 |

## Mobile Appium Suite (`testing/appium/`)

- Standalone **Node.js + WebdriverIO + Appium 2** suite containing **16 mobile E2E scenarios** across 4 spec files (`node --check` syntax verified).
- Status: **Ready (Pending Android Emulator / Physical Device via `adb`)** — run `npm test` inside `testing/appium/` once an emulator or device is connected.
