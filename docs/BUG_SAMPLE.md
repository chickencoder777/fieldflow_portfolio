# BUG-001: Duplicate Records Displayed When Loading Additional Results

| Field                | Details                   |
| -------------------- | ------------------------- |
| **Status**           | Open                      |
| **Severity**         | High                      |
| **Priority**         | High                      |
| **Type**             | Functional                |
| **Environment**      | Staging                   |
| **Browser**          | Google Chrome 131         |
| **Operating System** | macOS                     |
| **Reported By**      | QA                        |
| **Reproducibility**  | 3 out of 5 attempts (60%) |

## 1. Summary

When a user selects "Load More" on the document list, previously displayed records occasionally appear again, resulting in duplicate entries.

## 2. Preconditions

- User is logged in.
- Document list contains more records than the initial page limit.
- User has permission to view all listed documents.
- Initial page displays 25 records.

## 3. Steps to Reproduce

1. Navigate to the Documents page.
2. Confirm the initial list displays 25 records.
3. Scroll to the bottom of the list.
4. Select **Load More**.
5. Compare the newly loaded records against the original 25.
6. Repeat the action if necessary.

## 4. Expected Result

The application should retrieve and display the next set of records without repeating any previously displayed entries.

Each document should appear only once in the list, regardless of how many times additional results are loaded.

## 5. Actual Result

Some records from the initial page appear again after selecting "Load More".

The total number of displayed entries increases, but the number of unique records does not increase proportionally.

## 6. Reproducibility

Observed in 3 out of 5 attempts (60%).

The issue does not occur consistently.

## 7. Impact

- Users may mistakenly believe duplicate documents exist.
- Document counts become unreliable.
- Users may waste time reviewing the same records multiple times.
- Subsequent actions may be performed on duplicate entries.

## 8. Suggested Investigation

- Review pagination offset or cursor handling.
- Check whether the API returns overlapping record sets.
- Verify that records are uniquely identified when appended to the existing list.
- Investigate whether concurrent updates affect pagination.

## 9. Supporting Evidence

| Evidence         | Description                                                      |
| ---------------- | ---------------------------------------------------------------- |
| Screenshot       | Capture of duplicate records in the document list                |
| Screen Recording | Demonstration of the issue occurring after selecting "Load More" |
| API Response     | Compare records returned from consecutive pagination requests    |
| Console Logs     | Check for related frontend or API errors                         |

## 10. Additional Notes

This issue may affect other paginated views throughout the application.

Further testing should be performed on additional lists to determine whether the behaviour is isolated to the Documents page or affects pagination more broadly.

---

**QA Note:** Findings are based on observed application behaviour. The underlying cause has not yet been confirmed.
