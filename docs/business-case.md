# FieldFlow

## Quality Assurance Automation & Business Improvement Proposal

> Prepared by Jessie Ritter · For discussion with GroveWare

---

### The idea

Software changes can sometimes break things that were already working. A small
set of automated tests can recheck important workflows after a change, giving the
team quicker feedback and cutting down on repeated manual checks.

The proposal is to try this on a small scale, keep the current QA process, and
see whether the results are useful before investing in more automation.

The examples below are starting points for discussion, not confirmed GroveWare
workflows. GroveWare's actual products, processes, and costs should be confirmed
with the team. The figures are examples, not company data.

## 01 · Where could testing help?

Automated checks are most useful for workflows that matter, happen often, and
need to keep working as the software changes. These checks are often called
**regression tests**: they make sure existing behavior still works after an
update.

| Area to explore | Example check |
| --- | --- |
| Forms | After a form changes, check that it still accepts valid information and rejects invalid entries. |
| Field data | Check that submitted information is saved and appears correctly in the right record or report. |
| User access | Check that each role can do the right things and cannot access restricted actions. |
| Offline use | If the product supports offline work, check that new information syncs without being lost or duplicated. |
| Photos and timestamps | If the workflow uses them, check that photos and times are saved with the right submission. |
| Information shared between products | If MobiTask and eXFORMA pass information between them, check that the hand-off keeps the information accurate. |

These are possible areas to check, not claims about features or integrations that
are already in place. The best starting workflows should be chosen with the team:
how important are they to customers, how often do they change, and what happens
if they break?

## 02 · A small pilot

Start with one application and a few important workflows. Record how much time
those checks take today, automate the parts that are repeated, then compare the
new process with the old one.

```mermaid
flowchart LR
    A[Choose workflows and record current effort] --> B[Build a few automated checks]
    B --> C[Run them with current QA]
    C --> D[Compare time and results]
    D --> E{Worth continuing?}
    E -->|Yes| F[Add more checks gradually]
    E -->|Not yet| G[Adjust or stop]
```

| Step | What happens |
| --- | --- |
| **1. Choose** | Confirm the application and workflows, and record how they are tested now. |
| **2. Build** | Create a few clear, reliable checks using the tools the team already uses where possible. |
| **3. Compare** | Run the checks alongside manual QA and track time, failures, maintenance, and defects found. |
| **4. Decide** | Review the results and decide whether to expand, make changes, or stop. |

The pilot will need a non-production environment, authorized test accounts, safe
test data, and someone responsible for looking into failures. Automated checks
should support manual and exploratory testing, not replace it. A passing test
only confirms the behavior that the test actually checks.

## 03 · How to tell if it helps

Record a baseline before the pilot, then track the same measures while it runs.
That makes it easier to see whether time is being saved and whether the tests
are reliable enough to be useful.

| Measure | What it means | Before | During pilot |
| --- | --- | --- | --- |
| Time spent testing | Staff hours spent checking the selected workflows each cycle | `[___ hours / cycle]` | `[___ hours / cycle]` |
| Automated coverage | Selected important checks covered by reliable tests ÷ total selected checks | `[___%]` | `[___%]` |
| Defects found before release | Confirmed problems in the selected workflows found before release | `[___]` | `[___]` |
| Defects found after release | Confirmed problems in the selected workflows first reported after release | `[___]` | `[___]` |
| Test reliability | Runs that finish without a test or environment issue ÷ total runs | `[___%]` | `[___%]` |
| Test maintenance | Staff hours spent fixing or updating the tests | `[___ hours / period]` | `[___ hours / period]` |

More defects found before release may mean the tests are helping find problems
earlier. It does not necessarily mean the software has got worse. Problems
reported after release may take longer to compare, so test instability and
product defects should be counted separately.

## 04 · What could the time be worth?

Here is an example of how to estimate the value of time freed up by automation.
It is for illustration only, not a GroveWare estimate. In this example, the
**40 hours** are spent on repeatable QA checks that could be automated, not all
QA work. Manual, exploratory, and other testing would still be needed.

Suppose those checks currently take **40 hours each week**, and running and
maintaining the automated tests takes **5 hours a week**. That would free up
**35 hours a week**. Using **48 working weeks a year** and an estimated staff
cost of **$40 an hour**:

| Calculation | Example |
| --- | ---: |
| Current repeatable QA checks | 40 hours / week |
| Running and maintaining automated tests | 5 hours / week |
| Time freed up | **35 hours / week** |
| Time freed up in a year (35 × 48) | **1,680 hours / year** |
| Estimated value of that time (1,680 × $40) | **$67,200 / year** |

The $67,200 is the estimated value of time that could be spent on other work. It
is **not automatically money saved**. It counts as a cash saving only if it
reduces actual spending, such as overtime or outside testing. The estimate also
needs to account for the cost of building the tests and any extra licensing or
infrastructure.

### Fill in the actual figures

```text
Hours freed up each year =
  (current repeatable QA hours per week - automated test work per week)
  × working weeks per year

Estimated value of time freed up =
  hours freed up each year × staff cost per hour

Yearly automation cost =
  (initial setup cost ÷ years used to spread that cost)
  + yearly licensing and infrastructure costs

Net yearly value =
  estimated value of time freed up - yearly automation cost

Illustrative ROI =
  (net yearly value ÷ yearly automation cost) × 100%
```

| Figure to confirm | GroveWare value |
| --- | --- |
| Current time spent on repeatable QA checks | `[___ hours / week]` |
| Time spent running and maintaining automated tests | `[___ hours / week]` |
| Working weeks used for the calculation | `[___ weeks / year]` |
| Estimated staff cost | `[$___ / hour]` |
| Initial setup and implementation | `[$___ or ___ staff hours]` |
| Years used to spread the initial cost | `[___ years]` |
| Yearly licensing and infrastructure | `[$___ / year]` |

This ROI is based on the value of staff time, not necessarily cash savings. For
a cash ROI, use confirmed cost reductions instead. If the costs are not known,
or the yearly cost is zero, report the hours and estimated value without an ROI
percentage. Benefits such as quicker feedback and fewer customer disruptions
can also be tracked, but should not be given a dollar value without supporting
information.

### How different results change the estimate

The table below keeps the same example assumptions: 40 hours of repeatable QA
checks a week, 48 working weeks a year, and $40 per hour. The final row matches
the example above, with 5 hours a week spent running and maintaining the tests.
Actual results may be different.

| Reduction in selected QA effort | Hours freed up / week | Hours freed up / year | Estimated value / year |
| ---: | ---: | ---: | ---: |
| 25% | 10 | 480 | $19,200 |
| 50% | 20 | 960 | $38,400 |
| 75% | 30 | 1,440 | $57,600 |
| 87.5% (5 hours remain) | 35 | 1,680 | $67,200 |

## 05 · Things to watch

| Possible issue | How to handle it |
| --- | --- |
| Tests fail when nothing is wrong | Start with stable workflows and fix test or environment problems before adding more. |
| Product changes break the tests | Make test upkeep part of the plan and assign someone to own it. |
| Passing tests give a false sense of security | Be clear about what is covered and keep manual, exploratory, and usability testing. |
| Customer information ends up in test data | Use approved test accounts and safe, non-production data. |
| A new tool duplicates what's already in use | Check the current tools and development process before choosing anything new. |
| Savings look better on paper than in practice | Track the starting effort, test upkeep, and actual cost separately. |

## 06 · Recommended next step

Start with a short discussion to choose the application and workflows for the
pilot. A few useful questions:

1. Which workflow is important to customers and gets checked most often?
2. How is it tested now, and how long does that take?
3. What test environment, accounts, data, and tools are already available?
4. Who will look into failures and keep the tests up to date?
5. What results would make the pilot worth expanding?

Run the pilot alongside the current QA process, then review the time saved, test
reliability, defects found, and ongoing effort. Add more checks only if the
results make the extra work worthwhile.

**Related project documents:** [FieldFlow requirements](./BRD.md) · [QA strategy](./QA_STRATEGY.md) · [Technical QA proposal](./QA_BRD.md)
