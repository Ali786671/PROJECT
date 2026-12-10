# Agro QA Automation, Security Audit & CI/CD Guide

## 1. Repository Testing Structure
- `selenium-automation/` — Node.js Selenium WebDriver E2E Framework (**470 tests**)
- `appium-automation/` — Python Appium 2 Mobile Chrome on Android Emulator Framework (**510 tests**)
- `load-testing/` — k6, Artillery, JMeter & Asyncio Baseline (100 VUs / 60s), Stress, Spike & **420 Load Test Cases**
- `security-audit/` -> `Vulnerability Test Results/` — SAST, Dependency Scan, Non-Destructive DAST & **440 Security/API Cases**
- `.github/workflows/` — 5 GitHub Actions workflows:
  1. `deploy-and-test.yml` (Deploy Web App to GitHub Pages + Verify + Live Node.js Selenium E2E)
  2. `android-e2e.yml` (Android Emulator + Appium Mobile E2E)
  3. `load-testing.yml` (k6 100-VU Baseline + 420-Case Load Benchmarks)
  4. `security-review.yml` (Semgrep + Gitleaks + Trivy + pip-audit + 440-Case DAST/API Audit)
  5. `deploy-reports.yml` (Collects all workflow artifacts, builds `FINAL_TEST_SUMMARY.xlsx`, publishes `/reports/latest/` & `/reports/history/` to GitHub Pages)

## 2. Local Execution Guide
### Start FastAPI Backend
```bash
python backend/main.py 8000
```
### Run Node.js Selenium Suite
```bash
cd selenium-automation
npm install
BASE_URL=https://ali786671.github.io/PROJECT/ API_BASE_URL=http://127.0.0.1:8000 npm test
```
### Run Load Testing Suite
```bash
pip install -r load-testing/requirements.txt
BASE_URL=http://127.0.0.1:8000 python load-testing/run_load_suite.py
```
### Run Security Audit & Backend Discovery
```bash
pip install -r security-audit/requirements.txt
BASE_URL=http://127.0.0.1:8000 python security-audit/run_security_audit.py
```
### Run Android Appium Suite (with Emulator + Appium 2 Server running)
```bash
appium --port 4723 --allow-insecure chromedriver_autodownload
BASE_URL=http://10.0.2.2:8000/ API_BASE_URL=http://127.0.0.1:8000 python appium-automation/runners/run_appium_suite.py
```

## 3. Repository & GitHub Pages Configuration
- **Settings -> Pages -> Source**: `GitHub Actions` (`build_type: workflow`).
- **Workflow Permissions**: `Read and write permissions` (allows `deploy-reports.yml` to download artifacts & deploy Pages).
- **Live App URL**: `https://ali786671.github.io/PROJECT/`
- **Live QA Reports Hub**: `https://ali786671.github.io/PROJECT/reports/latest/execution-report.html`

## 4. Troubleshooting
- **GitHub Pages 404 right after deploy**: Wait 5–30 seconds for Pages CDN propagation (`verifyDeployment.js` polls up to 60s automatically).
- **Chromedriver mismatch on Android Emulator**: Start Appium with `--allow-insecure chromedriver_autodownload`.
- **Port 8000 in use**: Stop existing uvicorn process or choose an open port and update `API_BASE_URL`/`BASE_URL`.
