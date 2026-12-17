# FieldFlow AI Engineering Playbook

> A project-specific operating guide for AI coding assistants, QA partners, and
> developers. Use it to understand the system, make a small safe change, and
> prove the change works from the user's perspective.

## Mission

FieldFlow is a fictional field-service operations demo and QA portfolio project.
It brings together customer sites, assets, inspections, work orders, role-based
access, and browser/API tests. It is not a production service or a replica of
any proprietary product.

The goal of a contribution is not merely to make a screen or endpoint appear to
work. Preserve the whole behavior chain:

**user action → permission and validation → persisted state → visible result → regression coverage**

This file is a project playbook, not executable configuration. When using an
LLM on FieldFlow, include it in the working context or ask the assistant to
read it before making changes.

## System map

| Area                  | Source of truth                                                                                                                                  | Responsibility                                                                            |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| Startup               | [`run.py`](./run.py)                                                                                                                             | Runs Uvicorn at `127.0.0.1:8000`.                                                         |
| API and rules         | [`fieldflow/app.py`](./fieldflow/app.py)                                                                                                         | FastAPI routes, session checks, role checks, validation, workflow logic, and SQL queries. |
| Storage and seed data | [`fieldflow/database.py`](./fieldflow/database.py)                                                                                               | SQLite schema, connection lifecycle, password hashing, and demo records.                  |
| Page shell            | [`fieldflow/static/index.html`](./fieldflow/static/index.html)                                                                                   | Login form, navigation, content host, modal, toast, and static asset loading.             |
| Browser behavior      | [`fieldflow/static/app.js`](./fieldflow/static/app.js)                                                                                           | Navigation, API calls, page rendering, form submissions, and user feedback.               |
| Presentation          | [`fieldflow/static/styles.css`](./fieldflow/static/styles.css)                                                                                   | Layout, responsive rules, component styling, and status colors.                           |
| API tests             | [`tests/api/`](./tests/api)                                                                                                                      | Authentication, authorization, validation, persistence, and business workflows.           |
| Browser tests         | [`tests/e2e/`](./tests/e2e)                                                                                                                      | Playwright journeys through the real UI.                                                  |
| Product requirements  | [`docs/BRD.md`](./docs/BRD.md)                                                                                                                   | FieldFlow's intended scope and functional requirements.                                   |
| QA references         | [`docs/QA_STRATEGY.md`](./docs/QA_STRATEGY.md), [`docs/TEST_PLAN.md`](./docs/TEST_PLAN.md), and [`docs/TRACEABILITY.md`](./docs/TRACEABILITY.md) | Test priorities, scenarios, and requirement-to-test traceability.                         |

```mermaid
flowchart LR
    Person[Manager / Technician / Inspector] --> UI[index.html + app.js]
    UI -->|HTTP + session cookie| API[FastAPI app.py]
    API -->|validate + authorize| Rules[Workflow rules]
    Rules --> DB[(SQLite database.py)]
    DB --> API
    API --> UI
    APITests[pytest API tests] --> API
    BrowserTests[Playwright journeys] --> UI
```

### Request lifecycle

1. `index.html` loads the static UI; `app.js` checks the current session.
2. The browser sends JSON requests to `/api/...`; the session cookie identifies
   the signed-in user.
3. `app.py` checks authentication, role, and request data before applying a
   business rule.
4. `database.py` provides a SQLite connection. The connection context commits
   on success and closes afterward.
5. The browser handles the response, refreshes the relevant view, and shows a
   toast or an error.

## Domain rules to preserve

These are the critical invariants. A change that breaks one should include a
focused regression test.

### Roles and access

| Capability                           | Admin | Manager |     Technician     | Inspector |
| ------------------------------------ | :---: | :-----: | :----------------: | :-------: |
| View authenticated operational pages |  Yes  |   Yes   |        Yes         |    Yes    |
| Create work orders                   |  Yes  |   Yes   |         No         |    No     |
| Assign work to an active technician  |  Yes  |   Yes   |         No         |    No     |
| Update work-order status             |  Yes  |   Yes   | Assigned work only |    No     |
| Record an inspection                 |  Yes  |   Yes   |         No         |    Yes    |
| View operational reports             |  Yes  |   Yes   |         No         |    No     |
| View user directory                  |  Yes  |   No    |         No         |    No     |

Enforce access in the API, not only by hiding navigation or buttons in the
browser. UI role visibility is helpful feedback, not an authorization boundary.

### Work orders

- Titles are 4–120 characters; descriptions are 5–1000 characters.
- Priority must be `Low`, `Medium`, `High`, or `Critical`.
- The site must exist. If an asset is selected, it must belong to that site.
- An assignee must be an active user with the technician role.
- Valid statuses are `Open`, `In Progress`, `On Hold`, and `Completed`.
- A technician can only change a work order assigned to that technician.
- A successful status update must persist the requested value, not just return
  it in the API response.

### Inspections and corrective work

When an authorized user records a failed inspection, the API must:

1. Save the inspection.
2. Create an `Open`, `High` priority corrective work order with source
   `Inspection`.
3. Link the corrective work order to the inspection.
4. Mark the inspected asset `Needs Service`.
5. Record activity for the resulting actions.

Treat these as one workflow. Verifying only the success toast is insufficient:
read back the inspection, work order, and asset state.

```mermaid
sequenceDiagram
    actor Inspector
    participant UI as app.js
    participant API as app.py
    participant DB as SQLite
    Inspector->>UI: Submit failed inspection
    UI->>API: POST /api/inspections
    API->>API: Authenticate, authorize, validate
    API->>DB: Save inspection and corrective work order
    API->>DB: Mark asset Needs Service and add activity
    DB-->>API: Commit and return generated IDs
    API-->>UI: Inspection result + corrective order ID
    UI-->>Inspector: Confirmation and refreshed records
```

## How to make a change safely

Follow this loop. Keep it narrow and evidence-based.

1. **Find the owning layer.** Is the behavior in the UI, API, database, or test
   setup? Trace the call instead of editing the first matching string.
2. **Read the neighboring code and tests.** Match existing names, request
   shapes, error handling, and formatting.
3. **State the observable outcome.** Define what a user or API client should
   see before and after the change.
4. **Protect the invariant.** Check roles, relationships, valid states, and
   persisted data—not just the happy-path UI.
5. **Make the smallest complete change.** Update directly dependent callers and
   documentation, but avoid unrelated cleanup.
6. **Add a focused regression test.** Prefer API tests for rules and persistence;
   use Playwright when the user-visible journey matters.
7. **Run targeted checks, then report exactly what ran.** Never say a test
   passed unless it was executed.

### For bugs

Capture the following before proposing a fix:

- Preconditions and role.
- Exact actions or API request.
- Expected versus actual result.
- Whether the result persists after a fresh read or page reload.
- Reproducibility and user impact.
- Relevant logs, response, or screenshot when available.

Separate **confirmed cause** from **suspected cause**. If the code currently
works and the issue requires an intentional regression, label the report as a
sample or controlled reproduction. For example,
[`docs/BUG-002-WORK-ORDER-STATUS.md`](./docs/BUG-002-WORK-ORDER-STATUS.md)
describes a hypothetical status regression; the checked-in endpoint currently
uses the requested status value.

### For new features

- Define who can use it and who must be denied.
- Specify request/response data and validation.
- Identify how it affects related records and activity.
- Define the visible loading, success, empty, and error states.
- Add acceptance criteria that can be verified in a test.

## Test and demo commands

Create and activate the environment, install dependencies, and start the app:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Run API tests in another terminal. Their fixture redirects the database to a
temporary file:

```bash
pytest tests/api -v
```

For browser tests, keep the app running, install Chromium once, then run:

```bash
playwright install chromium
pytest tests/e2e -v
```

Run one manager-to-technician journey:

```bash
pytest tests/e2e/test_browser_journeys.py::test_manager_assigns_work_that_technician_completes -v
```

The browser suite is headed and deliberately slowed by default. For a live
walkthrough, increase the delays:

```bash
PLAYWRIGHT_SLOW_MO_MS=2000 \
PLAYWRIGHT_TYPING_DELAY_MS=80 \
pytest tests/e2e/test_browser_journeys.py::test_manager_assigns_work_that_technician_completes -v
```

Use `HEADLESS=1` for a headless run. `BASE_URL` can point the browser suite at a
different running instance. Browser journeys use the demo database, so use
unique test records and avoid destructive database resets unless explicitly
requested.

## LLM collaboration patterns

Give an assistant a task with **goal, context, constraints, acceptance checks,
and validation command**. Ask it to inspect the relevant code before proposing
or changing behavior.

### Copy-ready prompts

**Trace a workflow**

> Trace `[user action]` from the UI through the API to SQLite and its tests.
> Identify the relevant files, request/response shape, role checks, and
> persistence effects. Do not edit files. Call out any assumptions.

**Implement a feature**

> Add `[feature]` for `[roles]`. First inspect the existing patterns. Preserve
> the domain invariants in this playbook. Make the smallest complete change,
> add focused tests for success and denial/invalid input, update relevant docs,
> run the targeted tests, and summarize changed files and results.

**Investigate a bug**

> Investigate `[observed symptom]` using the code and tests. Reproduce or
> establish a test that would fail before the fix. Distinguish confirmed facts
> from hypotheses. Fix the root cause without unrelated refactoring, then run
> the targeted test and report its exact result.

**Review a change**

> Review this diff for behavior regressions, authorization gaps, incorrect
> persistence, broken role flows, and missing tests. Report only actionable
> findings with file locations and reproducible reasoning. Do not modify files.

## Guardrails and known limitations

- This is a local demo with synthetic records; do not introduce real customer
  data or secrets.
- The session secret and password salt are fixed demo values. They are not
  suitable for production.
- The project uses SQLite and does not have a migration framework. Treat schema
  changes as a data compatibility task; `IF NOT EXISTS` does not migrate
  existing data.
- Keep failures visible. Do not replace errors with success-shaped fallbacks or
  swallow exceptions.
- Do not claim browser tests ran if the server or browser was not started.
- [`docs/QA_BRD.md`](./docs/QA_BRD.md) is a separate proposal document; use
  [`docs/BRD.md`](./docs/BRD.md) as the requirements source for the FieldFlow
  demo.
