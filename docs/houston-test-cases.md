# Houston offline test cases

Automated in [`houston/offline/test_houston_data.py`](../houston/offline/test_houston_data.py). They check the demo data in Houston's `data` folder against its [data model](https://github.com/DiogoS7/Houston/blob/main/docs/data-model.md) (DM) and user stories.

| ID | What it checks | Based on | Result on 30 Dec 2026 |
|---|---|---|---|
| HOU-01 | Every CSV exists, has the expected columns and has rows | DM | Pass |
| HOU-02 | No duplicate records | DM | Pass |
| HOU-03 | Every lookup points to a record that exists | DM | Pass |
| HOU-04 | Choice columns only use values from the data model | DM | Pass |
| HOU-05 | Numbers are in range, such as proficiency 1 to 5 and allocation 1 to 100 | DM, S-01, S-09 | Pass |
| HOU-06 | No engagement or assignment ends before it starts | S-09 | Pass |
| HOU-07 | Assignments fall inside their engagement's dates | B-08 | Pass |
| HOU-08 | Nobody is allocated above 100% on any day | S-09 | Pass |
| HOU-09 | Timesheet weeks start on a Monday | DM | Pass |
| HOU-10 | Time entries fall inside their timesheet's week | B-01 | Pass |
| HOU-11 | A time entry is billable only if its engagement is | DM | Pass |
| HOU-12 | Timesheets past Draft have at least one time entry | B-02 | Pass |
| HOU-13 | A verified certification expires after its validity period | S-03 | Pass |
| HOU-14 | A passed certification has an achieved date | S-03 | Pass |
| HOU-15 | Past events are not dated after the data freeze, 12 Oct 2026 | S-03, README | Pass on retest ([DEF-001](#def-001-two-dates-are-after-the-data-freeze-date)) |
| HOU-16 | The only clients are Meridian Bank and Solenne Biosciences | README | Pass |

HOU-07 and HOU-11 are stricter than Houston's documents: an assignment outside its engagement isn't explicitly forbidden, and the billable flag only *defaults* from the engagement. Both are reasonable expectations for demo data.

## Defects

### DEF-001: two dates are after the data freeze date

| | |
|---|---|
| **Status** | Closed on 30 Dec 2026: fixed in Houston, retested, all checks pass. [Issue #1](https://github.com/DiogoS7/Ground-Control/issues/1) |
| **System** | Houston, demo data |
| **Test case and requirement** | HOU-15, S-03 ("an achieved date that is not in the future") |
| **Severity and priority** | 4 Trivial, Low |
| **Expected** | Houston's README says the data is frozen on 12 Oct 2026, so nothing that already happened is dated later |
| **Actual (before the fix)** | Sofia Carvalho passed *Salesforce Business Analyst* on 2026-10-20 (`consultant_certifications.csv`, line 23) and reviewed her skills on 2026-10-20 (`consultants.csv`, line 10) |
| **Fix** | Both dates moved to 2026-10-12 in Houston commit [`c9c0a93`](https://github.com/DiogoS7/Houston/commit/c9c0a93) |
