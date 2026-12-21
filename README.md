# FieldFlow — Field Operations Demo

An original fictional field-service/work-order application built as a QA engineering portfolio project. It demonstrates multi-page navigation, role-based access, persistent records, API validation and browser automation.

> Independent demonstration only. It is not GroveWare software, does not reproduce proprietary source code, and uses synthetic data.

## Features

- Dashboard with operational KPIs and activity
- Work orders: create, assign, prioritize and update status
- Inspections: record results; failed inspections generate corrective work orders
- Searchable asset register
- Customer and site directory
- Reports and administrator user directory
- Roles: administrator, manager, technician, inspector
- SQLite persistence, FastAPI JSON API, pytest and Playwright tests

## Quick start

Python 3.10+ recommended.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:8000.

All demo accounts use password `FieldFlow123!`:

| Username  | Role          |
| --------- | ------------- |
| admin     | Administrator |
| manager   | Manager       |
| tech      | Technician    |
| inspector | Inspector     |

The database seeds on first launch. Stop the server and delete `fieldflow.db` to reset demo data.

## Run tests

API: `pytest tests/api -v`

Browser tests: start the app in one terminal, run `playwright install chromium`, then `pytest tests/e2e -v`. Chromium opens headed by default and pauses 500 ms after each browser action. Set `PLAYWRIGHT_SLOW_MO_MS=1000` to pause one second between actions, or `PLAYWRIGHT_SLOW_MO_MS=0` to disable the delay. Set `PLAYWRIGHT_TYPING_DELAY_MS=80` to type into text fields character by character, with 80 ms between keystrokes.

For a slow presentation of the manager-to-technician workflow, run `PLAYWRIGHT_SLOW_MO_MS=2000 PLAYWRIGHT_TYPING_DELAY_MS=80 pytest tests/e2e/test_browser_journeys.py -k manager_assigns_work_that_technician_completes -v`. Use `HEADLESS=1 pytest tests/e2e -v` to run without a browser window. Set `BASE_URL` to override the default URL.

The browser suite currently has 11 implemented journeys and a reserved test slot for you to complete in `tests/e2e/test_browser_journeys.py`.

## Demonstration workflow

1. Sign in as `inspector`; open Inspections and submit a failed result.
2. Confirm the application creates a corrective work order and marks the asset Needs Service.
3. Sign in as `manager`; assign the new order to `tech`.
4. Sign in as `tech`; update the assigned work through In Progress to Completed.
5. Return as manager and inspect Reports.

## Structure

`fieldflow/app.py` contains API routes and business rules; `database.py` contains SQLite schema/seed data; `static/` contains the multi-page UI; `tests/api/` and `tests/e2e/` contain automation; `docs/` contains the [business improvement proposal](./docs/business-case.md), BRD, QA strategy, test plan and traceability.

## Limitations

This is a local portfolio demo, not production software. It uses a fixed demo session secret/password salt, SQLite and seeded sample accounts. Replace secrets, add CSRF protections, audit controls, production identity, migrations and deployment hardening before real use. No external integrations, billing, file upload, maps or offline mobile mode are implemented.
