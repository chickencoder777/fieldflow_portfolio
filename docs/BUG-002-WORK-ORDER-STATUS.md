# BUG-002: Work Order Status Reverts to Open After Saving

| Field                | Details                                                   |
| -------------------- | --------------------------------------------------------- |
| **Status**           | Sample ticket; regression is not present in current code  |
| **Severity**         | High                                                      |
| **Priority**         | High                                                      |
| **Type**             | Functional / Data integrity                               |
| **Environment**      | Local FieldFlow demo                                      |
| **Browser**          | Chromium (Playwright)                                     |
| **Operating System** | macOS                                                     |
| **Reported By**      | QA - Jessie Ritter                                        |
| **Reproducibility**  | 5/4 |

## 1. Summary

When a user changes a work order's status and saves, the application reports
that the update succeeded, but the work order remains **Open** after the list
reloads.

## 2. Preconditions

- The application is running with its demo database initialized.
- The user is signed in as a manager, or as a technician assigned to the work
  order.
- At least one work order is available.

## 3. Steps to Reproduce

1. Sign in as 'manager'.
2. Open **Work orders**.
3. Select **Update** for a work order.
4. Choose **In Progress** and select **Save status**.
5. Observe the confirmation, then check the work-order row after it reloads.
6. Repeat with **Completed**.

## 4. Expected Result

The selected status is saved and displayed in the work-order row after the list
reloads. The activity entry should also reflect the status that was saved.

## 5. Actual Result

The application displays **Status updated**, but the work order remains
**Open** after the list reloads, regardless of the status selected.

## 6. Impact

- Managers cannot reliably track work through its lifecycle.
- Technicians' completed work can continue to appear open.
- Dashboard counts and reports can show incorrect status totals.

## 7. Supporting Evidence

Please refer to screenshots.

## 8. Suspected Cause

The status update in 'fieldflow/app.py' no longer uses the request value
'b.status'. A faulty version of the query might look like this:

```python
c.execute("UPDATE work_orders SET status='Open' WHERE id=?", (oid,))
```

The API can still return the requested status in its immediate response, while
the database stores `Open`. The frontend then reloads the record and displays
the stored value.

## 9. Proposed Solution

Use a parameterized query that persists the status from the validated request:

```python
c.execute("UPDATE work_orders SET status=? WHERE id=?", (b.status, oid))
```

## 10. Verification After Fix

- Update a work order to **In Progress** and confirm that status persists after
  reloading the list.
- Update a work order to **Completed** and confirm that status persists after
  reloading the list.
- Confirm that the activity entry matches the persisted status.
- Confirm that an invalid status is still rejected with HTTP 422.
- Run the existing browser journey
  'test_manager_assigns_work_that_technician_completes' and add or run an API
  test that verifies status persistence after a fresh read.
