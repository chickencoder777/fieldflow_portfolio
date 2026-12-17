# QA Strategy

## Objective

Build confidence that core field operations are secure, predictable and usable across user roles. Prioritize critical workflows and authorization boundaries.

## Test levels

- **API integration:** authentication, permissions, validation, persistence and business workflows using a temporary SQLite database.
- **Browser end-to-end:** Playwright journeys across navigation, forms and visible workflow outcomes.
- **Exploratory:** responsive layouts, keyboard navigation, empty states, stale sessions, boundary values and unexpected user sequences.

## Risk priorities

- **P0:** unauthorized access; cross-user work-order changes; failed inspection not generating corrective action.
- **P1:** invalid references; bad status values; incorrect asset state; missing required fields.
- **P2:** search/filter usability; report totals; responsive layout and empty states.

## Environment and data

Local Python 3.10+ environment; SQLite; synthetic seeded users, customers and assets. API tests create an isolated database per test. Browser tests use the running local app and should use a resettable demo database.

## Entry/exit

Entry: dependencies installed, app starts, database initialized, demo credentials available. Exit: all P0/P1 tests pass and test environment/results are recorded.

## Known risks

Fixed demo session secret and password salt are for repeatable local testing only. Replace with environment-managed secrets and a production identity provider before deployment.
