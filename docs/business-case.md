# FieldFlow

## Quality Assurance Automation & Business Improvement Proposal

> Prepared by Jessie Ritter · For discussion with GroveWare

---

### Proposal at a glance

A small pilot of automated regression tests can show whether repeatable checks
for key workflows reduce manual testing effort and help catch regressions earlier.
Start with one agreed application and a few high-value workflows. Keep manual and
exploratory testing in place, then compare the results with a measured baseline.

| Start with | Measure | Decide |
| --- | --- | --- |
| A few important workflows | Testing effort, coverage, reliability, and defects | Expand, adjust, or stop based on the results |

This proposal uses the FieldFlow project and interview context as a starting
point. GroveWare's internal processes, costs, and performance data have not been
provided. The product examples and financial figures below are illustrative and
should be confirmed before being treated as actual requirements or results.

## 01 · Business opportunity

When an application changes, important workflows often need to be checked again.
Repeated manual checks take time, and the same scenarios may not always be tested
the same way. A focused automated test suite can repeat selected checks and give
the team faster feedback when expected behavior changes.

Potential areas to discuss include:

| Candidate area | Example check |
| --- | --- |
| Configurable forms | Confirm that a form accepts valid entries and rejects invalid ones after a configuration change. |
| Field data capture | Check that submitted information is saved and appears correctly in the expected record or report. |
| User permissions | Confirm that each role can access the right actions and is blocked from restricted ones. |
| Offline and synchronization | If offline use is supported, check that captured changes sync without loss or unintended duplicates. |
| Attachments and timestamps | If these are part of the workflow, check that files and times are recorded against the correct submission. |
| Cross-product workflows | If information passes between products such as MobiTask and eXFORMA, check the hand-off and resulting data. |

These are ideas to validate with the GroveWare team, not claims about current
product features or integrations. The first workflows should be chosen based on
customer impact, how often they change, the consequences of failure, and whether
they can be tested reliably.

## 02 · Recommended approach

Begin with a limited pilot rather than trying to automate an entire application.
Choose a few repeatable workflows with product, QA, and engineering input.
Automate the checks that matter most, run them alongside current testing, and
compare the effort and results.

```mermaid
flowchart LR
    A[Understand workflows and baseline] --> B[Choose pilot checks]
    B --> C[Automate selected checks]
    C --> D[Run alongside current QA]
    D --> E[Compare results]
    E --> F{Useful and reliable?}
    F -->|Yes| G[Expand gradually]
    F -->|Not yet| H[Improve or stop]
```

### Pilot phases

| Phase | Work | Evidence |
| --- | --- | --- |
| **1. Understand** | Confirm the application, current testing process, environment, user roles, and candidate workflows. Measure current effort. | Agreed scope and a usable baseline. |
| **2. Build** | Create a small set of maintainable UI or API checks, following existing team tools and conventions where possible. | Tests run repeatedly and explain failures clearly. |
| **3. Compare** | Run the checks alongside manual QA. Track time, coverage, failures, maintenance, and defects found. | Results that can be compared with the baseline. |
| **4. Decide** | Review the results, ongoing effort, and ownership with the team. | A clear decision to expand, adjust, or stop. |

The pilot will need a suitable non-production environment, authorized test
accounts, safe and repeatable test data, access to the chosen workflows, and a
clear owner for investigating failures.

Automated checks complement manual and exploratory testing; they do not replace
them. A passing test only provides evidence for the behavior it actually checks.

## 03 · Measuring results

Record a baseline before the pilot begins and use the same definitions during
the pilot. This makes it possible to tell whether automation is reducing effort
without overlooking maintenance or unreliable tests.

| Measure | What it shows | Baseline | Pilot result |
| --- | --- | --- | --- |
| Regression effort | Staff hours spent checking selected workflows per cycle | `[___ hours / cycle]` | `[___ hours / cycle]` |
| Automated coverage | Selected critical scenarios with reliable automated checks ÷ selected critical scenarios | `[___%]` | `[___%]` |
| Defects found before release | Confirmed defects in the pilot scope found before release | `[___]` | `[___]` |
| Escaped defects | Confirmed defects in the pilot scope first reported after release | `[___]` | `[___]` |
| Test reliability | Runs completed without an infrastructure or test-instability failure ÷ total runs | `[___%]` | `[___%]` |
| Maintenance effort | Staff hours spent diagnosing, fixing, or updating the tests | `[___ hours / period]` | `[___ hours / period]` |

The numbers need context. More defects found before release can mean that
testing is catching issues sooner, not that software quality has declined.
Escaped-defect trends may take longer to interpret. Test instability should be
tracked separately from actual product defects.

## 04 · Illustrative financial model

The example below shows how potential time savings can be estimated. It is an
illustration, not GroveWare data or a forecast.

Assume the selected regression checks currently take **20 hours per week** and a
pilot reduces that effort to **5 hours per week**. Also assume **48 working weeks
per year** and a loaded labor cost of **$50 per hour**.

| Calculation | Illustrative result |
| --- | ---: |
| Current regression effort | 20 hours / week |
| Remaining effort after automation | 5 hours / week |
| Potential time released | **15 hours / week** |
| Annual time released (15 × 48) | **720 hours / year** |
| Gross capacity value (720 × $50) | **$36,000 / year** |

The $36,000 is the estimated value of staff time that could be used for other
work. It is not automatically a cash saving. It becomes a cash saving only if it
reduces actual spending, such as overtime or external testing. The estimate also
does not subtract the cost of building, running, and maintaining the tests.

### Fill-in calculation

```text
Annual hours released =
  (baseline hours per week - pilot hours per week) × working weeks per year

Gross annual capacity value =
  annual hours released × loaded labor cost per hour

Annualized automation costs =
  (initial implementation cost ÷ years used to annualize it)
  + annual maintenance and infrastructure costs

Net annual capacity value =
  gross annual capacity value - annualized automation costs

Illustrative ROI =
  (net annual capacity value ÷ annualized automation costs) × 100%
```

| Input | GroveWare value |
| --- | --- |
| Current regression effort | `[___ hours / week]` |
| Regression effort during the pilot | `[___ hours / week]` |
| Working weeks used for annualization | `[___ weeks / year]` |
| Loaded labor cost | `[$___ / hour]` |
| Initial setup and implementation | `[$___ or ___ staff hours]` |
| Period used to annualize initial cost | `[___ years]` |
| Ongoing maintenance and infrastructure | `[$___ / year or ___ staff hours / year]` |

The ROI calculation is an estimate based on capacity value, not necessarily
financial savings. For a cash ROI, replace capacity value with confirmed cost
reductions. If costs are not known—or annualized costs are zero—report hours and
capacity value instead of an ROI percentage. Benefits such as earlier feedback
and reduced customer disruption are worth tracking, but should not be assigned a
dollar value without supporting data.

### Sensitivity example

The potential value depends on how much manual effort the pilot actually removes.
The table below keeps the same illustrative assumptions: 20 current hours per
week, 48 working weeks, and $50 per hour.

| Reduction in manual effort | Hours released / week | Annual hours released | Gross annual capacity value |
| ---: | ---: | ---: | ---: |
| 25% | 5 | 240 | $12,000 |
| 50% | 10 | 480 | $24,000 |
| 75% | 15 | 720 | $36,000 |

These are possible scenarios, not expected outcomes. Actual results will depend
on the workflows selected, test reliability, maintenance effort, and how much
manual checking remains necessary.

## 05 · Risks and practical controls

| Risk | Control |
| --- | --- |
| Unreliable tests create noise | Start with stable workflows and fix recurring test or environment issues before expanding. |
| Product changes require test updates | Assign an owner and include maintenance time in the results. |
| Passing tests create false confidence | Be clear about what is and is not covered; continue exploratory and usability testing. |
| Customer data is exposed | Use authorized non-production environments and synthetic or approved test data. |
| New tools duplicate existing work | Check the current framework and development workflow before selecting tools. |
| Savings are overstated | Measure a baseline, include ongoing costs, and distinguish capacity from cash savings. |

## 06 · Recommendation and next step

Start with a scoping discussion and agree on one application and a few high-value
workflows. Before building tests, confirm:

1. Which workflow matters most to customers and is repeated often?
2. How is it tested today, and how much time does that take?
3. What test environment, accounts, data, and automation tools are already available?
4. Who will investigate failures and maintain the tests?
5. What pilot result would justify expanding the work?

Then run the pilot alongside existing QA and review the measured results. Expand
only if the tests are reliable and the time or quality benefits justify their
ongoing cost.


**Related project documents:** [FieldFlow requirements](./BRD.md) · [QA strategy](./QA_STRATEGY.md) · [Technical QA proposal](./QA_BRD.md)
