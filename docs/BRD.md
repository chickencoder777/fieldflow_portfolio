# Business Requirements Document — FieldFlow

**Version:** 1.0 | **Status:** Fictional portfolio demonstration

## Business objective

Provide one workspace for field-service staff to coordinate customer sites, equipment, inspections and maintenance tasks, with clear ownership and corrective-action traceability.

## Stakeholders

Operations manager (prioritizes and assigns work); technician (completes assigned tasks); inspector (records asset condition); administrator (manages access); customer contact (represented in the customer directory).

## Scope

**In scope:** dashboard KPIs; customer/site and asset registers; work-order creation, assignment and status updates; inspection recording; failed-inspection corrective workflow; reports; role-based access.

**Out of scope:** billing, purchasing, route optimization, offline mobile mode, customer portal, notifications, external integrations and file uploads.

## Functional requirements

| ID    | Requirement                                                                       | Priority |
| ----- | --------------------------------------------------------------------------------- | -------- |
| FR-01 | Authenticated users can view dashboard KPIs and recent activity.                  | Must     |
| FR-02 | Managers/admins can create work orders linked to a valid site and optional asset. | Must     |
| FR-03 | Managers/admins can assign work to an active technician.                          | Must     |
| FR-04 | Technicians can view and update only assigned work.                               | Must     |
| FR-05 | Inspectors can record an asset inspection and notes.                              | Must     |
| FR-06 | A failed inspection automatically creates a high-priority corrective work order.  | Must     |
| FR-07 | A failed inspection marks the asset as Needs Service.                             | Must     |
| FR-08 | Managers/admins can view operational reports.                                     | Should   |
| FR-09 | Administrators can view the user directory.                                       | Should   |
| FR-10 | Users can search the asset register.                                              | Should   |

## Non-functional requirements

Security: enforce authorization server-side. Data integrity: validate site/asset/assignee relationships. Usability: persistent navigation. Maintainability: clear API boundaries and automated tests. Portability: local setup with Python and pip.

## Acceptance criteria

A manager can create and assign valid work; technicians cannot access reports or change others' work; inspectors can submit a failed inspection; failure creates a high-priority corrective order and updates asset state; manager sees the resulting work in the register and reports.
