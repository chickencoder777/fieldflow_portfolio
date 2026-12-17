# Requirements Traceability Matrix

| Requirement               | Implementation                       | Automated coverage                         |
| ------------------------- | ------------------------------------ | ------------------------------------------ |
| FR-01 Dashboard           | `GET /api/dashboard`                 | Authenticated dashboard/browser navigation |
| FR-02 Work order creation | `POST /api/work-orders`              | `test_manager_can_create_work_order`       |
| FR-03 Assignment          | Work-order assignee validation       | Manager creation test                      |
| FR-04 Technician scope    | `GET /api/work-orders`, status PATCH | `test_technician_sees_assigned_work_only`  |
| FR-05 Inspections         | `POST /api/inspections`              | Passed/failed tests                        |
| FR-06 Corrective action   | Inspection business rule             | Corrective-order API and E2E tests         |
| FR-07 Asset state         | Failed-inspection update             | Asset-state test                           |
| FR-08 Reports             | `GET /api/reports`                   | Technician denied reports                  |
| FR-09 User directory      | `GET /api/users`                     | Admin-only access test                     |
| FR-10 Asset search        | `GET /api/assets?q=`                 | Exploratory search cases                   |
