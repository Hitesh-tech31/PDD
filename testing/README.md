# RechargeMe Testing Suite & Reports

Complete QA, End-to-End, Mobile, and Baseline Load Testing workspace for RechargeMe.

## Structure

- **`master_suite/run_320_tests.py`** — **359 unique automated test cases** across Unit (80), Validation (71), Functional (101), UI/UX (64), and Deployment (43).
- **`selenium/run_selenium_e2e.py`** — **14 live Chrome headless Selenium WebDriver E2E scenarios** covering landing, auth, 3-step charger creation, availability toggle, Explore map (`Show All Areas`), filters, Analytics, Profile/Settings, Borrow Request, unlocked Pickup/Return PIN lifecycle, mutual Review, and mobile responsive viewport (`390×844`).
- **`appium/`** — Standalone **Node.js + WebdriverIO + Appium 2** mobile E2E suite (16 scenarios across 4 Mocha spec files) targeting the Expo React Native app (`../mobile/`).
- **`load/load_test.py`** — Async **300 concurrent virtual users × 60 seconds** baseline/load tester reporting RPS, Min, Avg, P50, P95, P99, Max latency, error rate, per-endpoint stats, and 5-second time-series windows.
- **`reports/generate_excel_report.py`** — Builds **`reports/RechargeMe_Test_Report.xlsx`** (5-sheet workbook with charts) and **`reports/RechargeMe_Test_Summary.md`** from real execution JSON outputs.

## Re-run Commands (Windows PowerShell)

```powershell
# 1. Run 359 automated tests (Unit, Validation, Functional, UI/UX, Deployment)
cd d:\PDD\RechargeME\backend
.\venv\Scripts\python.exe ..\testing\master_suite\run_320_tests.py

# 2. Run live Chrome Selenium E2E tests (requires backend :8000 and frontend :5173)
.\venv\Scripts\python.exe ..\testing\selenium\run_selenium_e2e.py

# 3. Run 300-VU x 60s baseline load test (requires backend :8000)
.\venv\Scripts\python.exe ..\testing\load\load_test.py --target http://127.0.0.1:8000 --vus 300 --duration 60 --think-ms 1000

# 4. Generate Excel Analysis Report & Markdown Summary
.\venv\Scripts\python.exe ..\testing\reports\generate_excel_report.py

# 5. Syntax-check or run Node.js Appium mobile E2E suite (requires emulator/device + Appium server)
cd d:\PDD\RechargeME\testing\appium
npm run check
# npm install && npx appium (in separate terminal), then:
# npm test
```
