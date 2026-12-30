# Test strategy

**Status:** outline, v0.1 · 30 Dec 2026. Sections marked *To decide* are still open.

## 1. Purpose

Ground Control checks that two systems do what their requirements say: [Launchpad](https://github.com/DiogoS7/Launchpad) (employee onboarding on Salesforce) and [Houston](https://github.com/DiogoS7/Houston) (consulting delivery on Power Platform). It is kept in its own repository so that testing stays separate from development.

## 2. Scope

| System | Version | Test basis | In scope |
|---|---|---|---|
| Launchpad | v1.1 | [BRD](https://github.com/DiogoS7/Launchpad/blob/main/docs/03-brd.md): FR-01 to FR-25, NFR-01 to NFR-06, US-01 to US-12 | API, UI, access rights |
| Launchpad agent | v2, in development | [Agent requirements](https://github.com/DiogoS7/Launchpad/blob/main/docs/04-agent-requirements.md) | After v2 ships |
| Houston | Repository content | [Data model](https://github.com/DiogoS7/Houston/blob/main/docs/data-model.md), user stories [B-01 to B-12](https://github.com/DiogoS7/Houston/blob/main/docs/user-stories.md) and [S-01 to S-12](https://github.com/DiogoS7/Houston/blob/main/docs/user-stories-v1.1.md) | Demo data; later the solution package and setup script |
| Houston to Launchpad link | Not built | Not written yet | After the link is built |

**Out of scope:** Houston's live app, flows and approvals. Its Power Platform environment was due to be suspended on 15 Dec 2026, before a live test cycle was run. Performance and penetration testing are also out.

## 3. Test levels and types

| Level | Where | Tool | Status |
|---|---|---|---|
| Unit | Launchpad's own repository (10 Apex tests) | Apex | Exists, not repeated here |
| Data quality | `houston/offline` | Python, pytest | Running in CI |
| API | `launchpad/api` | Postman CLI | Planned |
| UI end to end | `launchpad/ui` | Playwright | Planned |
| Manual and exploratory | `reports` | Test cycles | Planned |
| Static review | `docs` | Review of requirements | Planned |

## 4. What gets tested first

Launchpad's riskiest behaviour comes first:

| Priority | Risk | Requirements | Approach |
|---|---|---|---|
| 1 | Someone sees or changes a plan they shouldn't | NFR-01, FR-22, FR-24, VR-04, VR-05 | Run the same API request as each persona and compare the results |
| 2 | A plan moves forward when it isn't ready | FR-02, FR-05, FR-08, FR-19, FR-20 | State transitions, plus a decision table per validation rule |
| 3 | Tasks are missing, or go to the wrong person or date | FR-10, FR-11, FR-12, FR-18 | Start a plan and compare its tasks with the templates |
| 4 | HR reads wrong numbers | FR-15, FR-21, FR-25 | Compare the dashboard with values calculated from the API |

## 5. Test data

- **Launchpad:** its existing seed data and personas. Ana Ferreira (new hire), Ricardo Matos (manager), Sofia Pereira (project lead) and Tiago Lopes (completed plan).
- **Houston:** the CSVs in its repository, with two fictional clients, Meridian Bank and Solenne Biosciences.
- Tests that create records in Salesforce delete them afterwards, so the demo data stays as it was.
- No real personal data and no credentials in this repository. Secrets live in GitHub Actions secrets.

## 6. Entry and exit criteria for a test cycle

**Start when:** the version under test is tagged, the test cases are reviewed, and the seed data is loaded.

**Finish when:**
- every planned test case has been run
- all tests for Must requirements pass, or their defects are accepted in writing
- no Critical or Major defect is open
- the results are saved in `reports/`

## 7. Defects

Defects are GitHub Issues in this repository, created from the Defect template, with a severity, a priority, and the test case and requirement they trace to. They are numbered DEF-001, DEF-002 and so on.

Life cycle: **Open → In progress → Fixed → Retested → Closed**, or **Accepted** if it won't be fixed.

An automated test that fails because of a known defect is marked as an expected failure with the defect's number. When the defect is fixed, the build fails until the marker is removed, so none is forgotten.

## 8. Reporting

- Every CI run keeps its JUnit report for later analysis.
- Each finished cycle gets a folder in `reports/`, for example `reports/2027-01-launchpad-v1.1/`.
- A Power BI dashboard will show pass rate, defects and requirement coverage for both systems.

## 9. To decide

- [ ] How the API tests sign in to Salesforce as each persona, on a free Developer Edition org
- [ ] How test cases are recorded: Markdown in this repository, or a test management tool
- [ ] Sprint length, and how it fits alongside Launchpad's sprints
