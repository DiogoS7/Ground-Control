![Ground Control: independent testing for Launchpad and Houston](assets/ground-control-banner.png)

# Ground Control

[![CI](https://github.com/DiogoS7/Ground-Control/actions/workflows/ci.yml/badge.svg)](https://github.com/DiogoS7/Ground-Control/actions/workflows/ci.yml)

**Independent testing for two systems: one on Salesforce, one on Power Platform.**

Ground Control is a QA project. It takes the requirements of [Launchpad](https://github.com/DiogoS7/Launchpad) (employee onboarding on Salesforce) and [Houston](https://github.com/DiogoS7/Houston) (consulting delivery on Power Platform), turns them into test cases, runs them, and tracks what fails.

## Status

| Suite | What it covers | Tool | Status |
|---|---|---|---|
| **Houston offline** | Demo data against the data model and user stories: 16 test cases | Python, pytest | Running in CI |
| **Launchpad API** | Validation rules, plan life cycle, who can see which plan | Postman CLI | Planned |
| **Launchpad UI** | Key journeys in Lightning Experience | Playwright | Planned |
| **Quality dashboard** | Pass rate, defects and requirement coverage | Power BI | Planned |

The first run found one defect in Houston's demo data, [DEF-001](docs/houston-test-cases.md#defects). It has been fixed, retested and closed.

## Documents

- [Test strategy](docs/test-strategy.md): scope, risks, test levels, entry and exit criteria, defect process
- [Houston test cases](docs/houston-test-cases.md): each case with the requirement it traces to

## Run the tests

You need Python 3.10 or later, and Houston cloned into a `houston` folder next to this one.

```cmd
cd C:\Projects\ground-control
python -m pip install -r requirements.txt
python -m pytest
```

If Houston is somewhere else, set `HOUSTON_DIR` to its folder first.

## Repository structure

```
├── assets/            README images
├── dashboard/         Power BI quality dashboard (planned)
├── docs/              Test strategy and test cases
├── houston/offline/   Data tests that need no Power Platform environment
├── launchpad/api/     Postman collections (planned)
├── launchpad/ui/      Playwright tests (planned)
└── reports/           Results of finished test cycles
```

## Why Houston is only tested offline

Houston's Power Platform environment was due to be suspended on 15 Dec 2026, so its app and flows can't be tested live. The suite checks what is in its repository, which keeps it free and runnable for good. Launchpad's Salesforce org is still available, so it will be tested live.

## License

© 2026 Diogo Santos, all rights reserved. You can look at the code and try it, but not reuse it: see [LICENSE](LICENSE).
