# Test Plan

| ID      | Area       | Scenario                            | Expected result                             | Level |
| ------- | ---------- | ----------------------------------- | ------------------------------------------- | ----- |
| AUTH-01 | Login      | Valid credentials                   | Session established                         | API   |
| AUTH-02 | Login      | Invalid password                    | 401; no session                             | API   |
| AUTH-03 | Session    | Private endpoint while signed out   | 401                                         | API   |
| RBAC-01 | Reports    | Technician requests reports         | 403                                         | API   |
| RBAC-02 | Users      | Manager requests user directory     | 403                                         | API   |
| WO-01   | Creation   | Manager creates valid work order    | Record persisted                            | API   |
| WO-02   | Validation | Asset belongs to different site     | 422                                         | API   |
| WO-03   | Status     | Unknown status supplied             | 422                                         | API   |
| WO-04   | Ownership  | Technician lists assigned work      | Only assigned work returned                 | API   |
| INSP-01 | Inspection | Failed inspection submitted         | High-priority corrective work order created | API   |
| INSP-02 | Inspection | Passed inspection submitted         | No corrective order created                 | API   |
| INSP-03 | Asset      | Failed inspection                   | Asset changes to Needs Service              | API   |
| UI-01   | Navigation | Manager visits main pages           | Pages load                                  | E2E   |
| UI-02   | Workflow   | Inspector submits failed inspection | Corrective order visible                    | E2E   |
| UI-03   | Role UI    | Technician signs in                 | Reports/admin navigation unavailable        | E2E   |

## Exploratory scenarios

Try empty/long titles, partial and mixed-case asset searches, no-result searches, refresh while authenticated, sign out then browser back, repeated submit clicks, and viewport widths 375/768/desktop. Verify keyboard focus and readable validation feedback.
