# Digipay Top-up QA

End-to-end tests for the Digipay mobile top-up flow on the live site [https://app.mydigipay.com](https://app.mydigipay.com).

The suite checks both the UI and the API traffic that the app itself sends. Payment is never completed. The fixed scenario goes to the bank gateway, cancels, and asserts the failed receipt.

## What is covered

- Login is a precondition. It is not a separate login suite.
- `F01` is the required cancellation flow, with UI and API assertions.
- `D01` to `D18` are the designed positive and negative cases.
- A small session smoke test checks that a saved login can open top-up.
- Exploratory product findings are documented in `docs/EXPLORATORY_FINDINGS.md`. They are not automated as passing tests.

Parametrized rows count as one designed case. Pytest currently collects 28 tests because of those rows and the smoke test.

## Prerequisites

- Python 3.14
- A Digipay account that receives SMS OTP
- Chromium, installed through Playwright
- Optional: Allure Commandline and Java 17, only if you want the local Allure HTML report

The tests run against the real Digipay environment. Use a real valid top-up number for `F01`, then cancel at the gateway. Do not complete payment.

## Installation

Windows PowerShell:

```powershell
cd digipay-topup-qa
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
Copy-Item .env.example .env
```

Then edit `.env` and fill in the phone numbers. Do not commit `.env`, OTP codes, tokens, or `storage_state.json`.

## Environment variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `DIGIPAY_BASE_URL` | Yes | App URL, default `https://app.mydigipay.com` |
| `DIGIPAY_API_BASE_URL` | Yes | API host used by the app |
| `DIGIPAY_PHONE` | Yes | Login phone number |
| `DIGIPAY_OTP` | No | Leave empty to type the SMS code in the headed browser |
| `TOPUP_PHONE` | No | Real number for `F01`. Falls back to `DIGIPAY_PHONE` |
| `DIGIPAY_FAKE_TOPUP_PHONE` | No | Reserved fake number. Current designed cases use values from `test_data/topup.py` |
| `DIGIPAY_ACCESS_TOKEN` | No | Unused. Session reuse comes from `storage_state.json` |
| `DIGIPAY_REFRESH_TOKEN` | No | Unused. Session reuse comes from `storage_state.json` |
| `SLOW_MO_MS` | No | Loaded by config. Local headed speed currently comes from `pytest.ini` (`--slowmo 500`) |

## First login

The first headed run opens Chromium. If `DIGIPAY_OTP` is empty, type the SMS code in the browser and click تایید و ادامه. After a successful login the session is saved to `storage_state.json` and later tests reuse it.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/topup/test_session_smoke.py -s
```

If the saved session expires, the next local run logs in again. GitHub Actions cannot read SMS, so CI fails immediately when the saved session is missing or expired.

## Local headed run

`pytest.ini` already selects Chromium, headed mode, and `--slowmo 500`.

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Useful subsets:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/topup/test_fixed_topup.py -s
.\.venv\Scripts\python.exe -m pytest tests/topup/test_designed_topup.py -s
```

Each test is independent. Designed cases open `/top-up` directly so they start from the same form.

## Reports

After a run:

- Allure raw results: `reports/allure-results`
- JUnit XML: `reports/junit.xml`
- Playwright videos: `test-results/`

`--video=on` records every test. Failed-test evidence is the video plus the Allure/JUnit result.

To open the Allure HTML report locally:

```powershell
allure serve reports/allure-results
```

`allure-pytest` only writes result files. The Allure Commandline is needed to generate or serve the HTML report.

## Real responses and mocks

Most cases use live Digipay responses. API checks wait for the requests and responses that the UI itself triggers.

| Case | Network |
| --- | --- |
| Smoke, `F01`, `D01`–`D13`, `D16`–`D18` | Real Digipay responses |
| `D14` | `POST /app-pay/ticket` is mocked with HTTP 422 and a provider error body |
| `D15` | `POST /app-pay/ticket` is aborted to simulate a dropped network |

`F01` uses the real bank gateway and cancels there. No test clicks the default credit pay button.

Exploratory mocks, such as changing the `features` amount, were used only to confirm product findings. Those findings stay in `docs/EXPLORATORY_FINDINGS.md` and are not part of the passing suite.

## GitHub Actions

Workflow: `.github/workflows/ci.yml`

On push or pull request, CI:

1. Installs Python 3.14, Playwright Chromium, Allure, and `xvfb`
2. Restores the saved session and writes `.env` from repository secrets
3. Runs the suite headed under `xvfb-run`
4. Publishes a pytest summary, the Allure report, and test videos

Required repository secrets:

- `DIGIPAY_PHONE`
- `STORAGE_STATE_B64`
- `TOPUP_PHONE` if it differs from the login phone
- `DIGIPAY_FAKE_TOPUP_PHONE` is optional

Create the session secret after a successful local login:

```powershell
.\.venv\Scripts\python.exe scripts\encode_storage_state.py
```

Put the printed value in `STORAGE_STATE_B64`. If that session expires, log in locally again, refresh the secret, and rerun the workflow.

CI artifacts:

- `allure-report`
- `playwright-videos`

The Actions run page also shows the pytest summary written by `scripts/write_ci_summary.py`.

## CI limitations

GitHub-hosted runners are outside Iran. Digipay and the Shaparak bank gateway can refuse or stall those foreign connections. Local headed runs on an Iranian connection are the reliable path for the full suite.

Two CI behaviours have already been observed:

1. **Shaparak redirect.** Designed tests can pass because most of them stay inside Digipay. `F01` reaches payment, then waits for `bpm.shaparak.ir`. From GitHub that bank page may never open, so the fixed cancellation scenario fails even when the earlier Digipay steps worked.
2. **Blue splash screen.** In later runs the app stayed on the Digipay blue splash and never showed login or خدمات. Every test then failed in `wait_for_app_ready` after 30 seconds. The videos show only that blue page.

These failures come from the runner location and the live Iranian payment path. They are not caused by a missing local session when `STORAGE_STATE_B64` is valid. If CI stays on the splash or never reaches Shaparak, rerun locally with:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Docker

`Dockerfile` is still a placeholder. There is no Docker run path yet. Use the local headed command or GitHub Actions.

## Project structure

The layout follows the task suggestion, with documentation files under `docs/`:

```text
digipay-topup-qa/
├─ tests/topup/          BDD features and pytest bindings
├─ steps/                Given / When / Then steps
├─ pages/                Page objects
├─ components/           Shared UI pieces
├─ test_data/            Observed labels, amounts, and sample numbers
├─ utils/                Config, session, API helpers
├─ docs/
│  ├─ TEST_DESIGN.md            Case goals, techniques, and expected results
│  ├─ EXPLORATORY_FINDINGS.md   Product issues found during exploration
│  └─ DESIGN_NOTES.md           Selectors and flaky-test notes
├─ scripts/              CI session encoding and summary helpers
├─ reports/              Allure results and JUnit XML
├─ .env.example
├─ conftest.py
├─ pytest.ini
├─ requirements.txt
└─ .github/workflows/ci.yml
```

`docs/DESIGN_NOTES.md` is the selector and stability note requested by the task.

## Safety notes

- The target site is a real wallet. These tests cancel before payment.
- Keep secrets out of git.
- Refresh `storage_state.json` and `STORAGE_STATE_B64` when Digipay expires the session.
