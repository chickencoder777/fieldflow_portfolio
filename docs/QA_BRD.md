# Business Requirements Document

## Introducing Automated Testing at GroveWare

**Prepared by:** Jessie Ritter  
**Document Type:** Business Requirements Document / Proposal  
**Status:** Proposed

---

## 1. Overview

As software grows, so does the amount of testing required to make sure existing functionality continues to work as expected.

A change to one feature can sometimes cause an unexpected issue somewhere else. This is particularly relevant in configurable software, where forms, workflows, permissions, reporting, and data collection may all depend on one another.

This proposal outlines the introduction of an automated test suite to help GroveWare identify these issues earlier, reduce repetitive manual testing, and improve confidence in software changes.

The idea isn't to replace manual QA. It's to automate the repetitive tests that need to be performed over and over again, allowing more time to be spent on new features, exploratory testing, and investigating actual problems.

## 2. The Problem

Without automated regression testing, developers and QA personnel may need to manually revisit the same functionality every time a change is made.

Some potential challenges include:

- **Repetitive testing:** The same workflows need to be tested after multiple updates.
- **Regression issues:** Changes can unintentionally break existing functionality.
- **Inconsistent coverage:** Not every scenario is necessarily tested each time.
- **Time constraints:** Manual testing can become a bottleneck as the application grows.
- **Late discovery:** Issues may not be identified until they reach a later testing stage or a customer encounters them.

An automated test suite would provide a consistent way to validate existing functionality whenever relevant changes are introduced.

## 3. Proposed Solution

Introduce an automated testing framework using Python, Playwright, and pytest.

These tools would allow tests to interact with the application much like a real user: logging in, navigating pages, completing forms, submitting information, changing settings, and verifying the results.

The framework could also validate API responses and backend behaviour where appropriate.

**How it would work:**

1. A developer makes a change to the application.
2. The automated test suite runs against a development or staging environment.
3. Tests execute predefined user scenarios.
4. The application is checked against expected results.
5. Failures are recorded, with relevant screenshots and debugging information.
6. Developers investigate and resolve any issues before the change progresses.

The tests could eventually be integrated into GroveWare's existing development workflow so they run automatically when changes are submitted.

## 4. What Should Be Tested?

The initial focus should be on functionality that is important to customers and likely to be affected by future development.

For example:

| Area                  | Example automated tests                                                       |
| --------------------- | ----------------------------------------------------------------------------- |
| Login and permissions | Login, logout, invalid credentials, role restrictions.                        |
| Forms                 | Required fields, validation, saving and submitting information.               |
| Workflows             | Task assignments, status changes, conditional steps.                          |
| Data collection       | Correctly saving and retrieving submitted information.                        |
| Synchronization       | Handling interrupted connections and duplicate submissions, where applicable. |
| Reporting             | Report generation, filters, calculations, PDF downloads.                      |
| Configuration         | Creating and editing configurations without affecting existing functionality. |

For MobiTask, particular attention could be given to mobile data collection, attachments, and synchronization.

For eXFORMA, configurable forms, workflow logic, and report generation could be good starting points.

These areas would need to be confirmed with the development team before implementation.

## 5. Example: Automated Form Submission

Consider a developer making changes to an existing inspection form.

Rather than manually checking the entire process after every relevant update, an automated test could:

1. Open the application.
2. Log in using a test account.
3. Navigate to the inspection form.
4. Enter sample information.
5. Submit the form.
6. Verify that the submission was successful.
7. Retrieve the submitted record and confirm that the information was saved correctly.

If something breaks, the test reports the failure instead of requiring someone to discover it manually.

A simplified example using Python and Playwright:

```python
def test_inspection_submission(page):

    page.goto("http://localhost:8000")

    # Log in
    page.get_by_label("Username").fill("test_user")
    page.get_by_label("Password").fill("test_password")
    page.get_by_role("button", name="Log in").click()

    # Navigate to inspections
    page.get_by_role("link", name="Inspections").click()

    # Complete the form
    page.get_by_label("Inspection Name").fill(
        "Automated Test"
    )

    # Submit
    page.get_by_role("button", name="Submit").click()

    # Verify the result
    expect(
        page.get_by_text("Inspection submitted successfully")
    ).to_be_visible()
```

_Illustrative example. Actual selectors and workflows would depend on GroveWare's application._

## 6. Advantages and Disadvantages

Automation has some significant advantages, but it's also important to consider the time and maintenance involved.

| Advantages                                | Disadvantages                                        |
| ----------------------------------------- | ---------------------------------------------------- |
| Less time spent repeating manual tests.   | Initial time required to build the framework.        |
| Issues can be identified earlier.         | Tests need maintenance when the application changes. |
| Consistent testing across releases.       | Poorly designed tests can produce false failures.    |
| More regression scenarios can be covered. | Requires a stable test environment and test data.    |
| Faster feedback for developers.           | Not every scenario can or should be automated.       |
| Test cases become reusable documentation. | Tests require ongoing ownership and maintenance.     |

The biggest consideration is making sure the tests are reliable. An automated suite that constantly produces false failures can quickly become more of a burden than a benefit.

For that reason, it's better to start small and prioritize quality over quantity.

Manual testing would still be necessary for exploratory testing, usability, visual issues, and scenarios that require human judgment.

## 7. Implementation Plan

Rather than attempting to automate the entire application immediately, the implementation could be broken into a few stages.

**Phase 1 – Understand the existing application**

- Review the application and its main workflows.
- Identify areas that require repetitive manual testing.
- Review existing QA processes and documentation.
- Determine which workflows are most important to customers.

**Phase 2 – Build the framework**

- Set up Python, Playwright, and pytest.
- Establish a reusable test structure.
- Configure test accounts and sample data.
- Set up screenshots and failure reporting.

**Phase 3 – Start with a small test suite**

Begin with approximately 10–20 high-priority scenarios, such as:

- Authentication and permissions.
- Form validation and submission.
- Workflow updates.
- Data retrieval.
- Report generation.

**Phase 4 – Integrate into development**

Where possible, connect the test suite to the existing Git and CI/CD workflow.

Tests could run automatically when a pull request is submitted, providing developers with feedback before changes are merged.

**Phase 5 – Expand and maintain**

As the application evolves, additional tests can be introduced alongside new features and bug fixes.

## 8. Requirements and Considerations

Before implementation, a few things would need to be established:

- Access to a development or staging environment.
- Test accounts with different permission levels.
- Sample data that can be safely created and reset.
- An understanding of the application's architecture.
- Access to the existing development and version-control workflow.
- Agreement on which workflows should be prioritized.

Python and Playwright are a proposed starting point, not necessarily the only option. If GroveWare already has an established testing framework, extending what is already in place may make more sense.

Testing should also remain separate from production customer data.

## 9. Measuring Success

The purpose of introducing automation should be to make testing more efficient, not simply to increase the number of test scripts.

A small pilot could be measured using:

- Time required to validate selected workflows manually versus automatically.
- Number of regression scenarios covered.
- Number of defects identified before release.
- Test reliability and frequency of false failures.
- Time required to maintain the test suite.

For example, if a particular group of workflows takes four hours to validate manually, but an automated suite can perform the same checks in 15 minutes, that represents a potentially significant time saving.

These figures are illustrative; actual savings would need to be measured during the pilot.

## 10. Recommendation

The recommended approach would be to start with one application and a small number of frequently used workflows.

Build a working test suite, run it alongside the existing QA process, and compare the results.

If it demonstrates that repetitive testing time is reduced and issues are being identified earlier, the framework can gradually be expanded.

There's no need to automate everything at once. Even a relatively small collection of reliable regression tests could provide value.

## 11. Conclusion

Automated testing is ultimately about protecting functionality that already works while continuing to develop new features.

For software involving configurable forms, workflows, data collection, and reporting, changes can have effects beyond the specific feature being modified.

Having a repeatable way to validate those existing workflows would give developers more confidence when introducing changes and reduce the amount of time spent manually checking the same functionality.

The goal is simple: **spend less time repeatedly testing what should already work, and more time improving what comes next.**
