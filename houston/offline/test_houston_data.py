"""Houston offline suite: checks the demo data against Houston's data model and user stories.

Each test carries the ID of its test case in docs/houston-test-cases.md.
"""
from datetime import date, timedelta

import pytest
from conftest import day, report

# The README says the demo data is frozen on this date.
FREEZE_DATE = date(2026, 10, 12)

# Known defects. The test still runs, but its failure is expected. Once the defect is
# fixed the test passes, which breaks the build until this marker is removed.
DEF_001 = pytest.mark.xfail(strict=True, reason="DEF-001: two dates are after the data freeze date")

COLUMNS = {
    "clients": "hou_name hou_industry hou_country",
    "consultants": "hou_name hou_email hou_grade hou_practice hou_targetutilisation hou_manager hou_skillsreviewed",
    "engagements": "hou_name hou_client hou_startdate hou_enddate hou_status hou_billable",
    "skills": "hou_name hou_category",
    "consultant_skills": "hou_consultant hou_skill hou_proficiency hou_lastused",
    "engagement_skills": "hou_engagement hou_skill hou_requiredlevel hou_headcount",
    "assignments": "hou_consultant hou_engagement hou_allocation hou_startdate hou_enddate",
    "timesheets": "hou_name hou_consultant hou_weekstart hou_status hou_approver",
    "time_entries": "hou_timesheet hou_engagement hou_date hou_hours hou_billable",
    "certifications": "hou_name hou_code hou_vendor hou_level hou_validitymonths hou_skill",
    "consultant_certifications": "hou_consultant hou_certification hou_status hou_targetdate "
                                 "hou_achieveddate hou_expirydate hou_verified",
}

UNIQUE = {
    "clients": ["hou_name"],
    "consultants": ["hou_name"],
    "engagements": ["hou_name"],
    "skills": ["hou_name"],
    "certifications": ["hou_name"],
    "timesheets": ["hou_consultant", "hou_weekstart"],
    "consultant_skills": ["hou_consultant", "hou_skill"],
    "engagement_skills": ["hou_engagement", "hou_skill"],
}

# (table, column, table it points to, may be empty)
LOOKUPS = [
    ("consultants", "hou_manager", "consultants", True),
    ("engagements", "hou_client", "clients", True),
    ("consultant_skills", "hou_consultant", "consultants", False),
    ("consultant_skills", "hou_skill", "skills", False),
    ("engagement_skills", "hou_engagement", "engagements", False),
    ("engagement_skills", "hou_skill", "skills", False),
    ("assignments", "hou_consultant", "consultants", False),
    ("assignments", "hou_engagement", "engagements", False),
    ("timesheets", "hou_consultant", "consultants", False),
    ("timesheets", "hou_approver", "consultants", True),
    ("time_entries", "hou_timesheet", "timesheets", False),
    ("time_entries", "hou_engagement", "engagements", False),
    ("certifications", "hou_skill", "skills", False),
    ("consultant_certifications", "hou_consultant", "consultants", False),
    ("consultant_certifications", "hou_certification", "certifications", False),
]

CHOICES = [
    ("clients", "hou_industry", {"Banking", "Insurance", "Retail", "Public Sector", "Utilities", "Life Sciences"}),
    ("consultants", "hou_grade", {"Analyst", "Consultant", "Senior Consultant", "Manager"}),
    ("consultants", "hou_practice", {"Power Platform", "Salesforce", "Data & AI", "Business Analysis"}),
    ("engagements", "hou_status", {"Pipeline", "Active", "Closed"}),
    ("engagements", "hou_billable", {"Yes", "No"}),
    ("skills", "hou_category", {"Technical", "Functional", "Platform"}),
    ("timesheets", "hou_status", {"Draft", "Submitted", "Approved", "Rejected"}),
    ("certifications", "hou_vendor", {"Microsoft", "Salesforce", "Scrum.org", "IIBA", "Other"}),
    ("certifications", "hou_level", {"Fundamentals", "Associate", "Expert", "Professional"}),
    ("consultant_certifications", "hou_status", {"Planned", "In progress", "Passed", "Expired"}),
    ("consultant_certifications", "hou_verified", {"Yes", "No"}),
]

# (table, column, lowest, highest)
RANGES = [
    ("consultants", "hou_targetutilisation", 0, 100),
    ("consultant_skills", "hou_proficiency", 1, 5),
    ("engagement_skills", "hou_requiredlevel", 1, 5),
    ("assignments", "hou_allocation", 1, 100),
    ("time_entries", "hou_hours", 0, 12),
]


def add_months(start: date, months: int) -> date:
    years, month = divmod(start.month - 1 + months, 12)
    last_day = (date(start.year + years + (month == 11), (month + 1) % 12 + 1, 1) - timedelta(days=1)).day
    return date(start.year + years, month + 1, min(start.day, last_day))


@pytest.mark.parametrize("table", COLUMNS)
def test_hou_01_file_has_the_expected_columns_and_rows(data, table):
    assert table in data, f"{table}.csv is missing"
    assert data[table].columns == COLUMNS[table].split()
    assert len(data[table]) > 0


@pytest.mark.parametrize("table", UNIQUE)
def test_hou_02_records_are_unique(data, table):
    seen, problems = set(), []
    for row in data[table]:
        key = tuple(row[c] for c in UNIQUE[table])
        if key in seen:
            problems.append((row, f"duplicate {key}"))
        seen.add(key)
    assert not problems, report(data[table], problems)


@pytest.mark.parametrize("table, column, target, optional", LOOKUPS, ids=lambda v: str(v))
def test_hou_03_lookups_point_to_existing_records(data, table, column, target, optional):
    names = data[target].values("hou_name") | ({""} if optional else set())
    problems = [(r, f"{column} '{r[column]}' is not in {target}") for r in data[table] if r[column] not in names]
    assert not problems, report(data[table], problems)


@pytest.mark.parametrize("table, column, allowed", CHOICES, ids=lambda v: v if isinstance(v, str) else "")
def test_hou_04_choices_are_in_the_data_model(data, table, column, allowed):
    problems = [(r, f"{column} '{r[column]}' is not allowed") for r in data[table] if r[column] not in allowed]
    assert not problems, report(data[table], problems)


@pytest.mark.parametrize("table, column, low, high", RANGES, ids=lambda v: str(v))
def test_hou_05_numbers_are_in_range(data, table, column, low, high):
    problems = [(r, f"{column} {r[column]} is outside {low} to {high}")
                for r in data[table] if not low <= float(r[column]) <= high]
    assert not problems, report(data[table], problems)


@pytest.mark.parametrize("table", ["engagements", "assignments"])
def test_hou_06_end_date_is_not_before_start_date(data, table):
    problems = [(r, f"ends {r['hou_enddate']}, before {r['hou_startdate']}")
                for r in data[table] if day(r["hou_enddate"]) < day(r["hou_startdate"])]
    assert not problems, report(data[table], problems)


def test_hou_07_assignments_fall_inside_their_engagement(data):
    engagements, problems = data["engagements"].by("hou_name"), []
    for r in data["assignments"]:
        e = engagements[r["hou_engagement"]]
        if day(r["hou_startdate"]) < day(e["hou_startdate"]) or day(r["hou_enddate"]) > day(e["hou_enddate"]):
            problems.append((r, f"{r['hou_consultant']} is assigned outside {e['hou_name']}'s dates"))
    assert not problems, report(data["assignments"], problems)


def test_hou_08_no_consultant_is_allocated_above_100_percent(data):
    problems = []
    for r in data["assignments"]:
        # Total allocation can only rise on a day an assignment starts, so checking those days is enough.
        start = day(r["hou_startdate"])
        total = sum(int(o["hou_allocation"]) for o in data["assignments"]
                    if o["hou_consultant"] == r["hou_consultant"]
                    and day(o["hou_startdate"]) <= start <= day(o["hou_enddate"]))
        if total > 100:
            problems.append((r, f"{r['hou_consultant']} is at {total}% on {start}"))
    assert not problems, report(data["assignments"], problems)


def test_hou_09_timesheet_weeks_start_on_a_monday(data):
    problems = [(r, f"{r['hou_weekstart']} is not a Monday")
                for r in data["timesheets"] if day(r["hou_weekstart"]).weekday() != 0]
    assert not problems, report(data["timesheets"], problems)


def test_hou_10_time_entries_fall_inside_their_timesheet_week(data):
    timesheets, problems = data["timesheets"].by("hou_name"), []
    for r in data["time_entries"]:
        start = day(timesheets[r["hou_timesheet"]]["hou_weekstart"])
        if not start <= day(r["hou_date"]) <= start + timedelta(days=6):
            problems.append((r, f"{r['hou_date']} is outside the week of {start}"))
    assert not problems, report(data["time_entries"], problems)


def test_hou_11_time_entry_billable_flag_matches_the_engagement(data):
    engagements = data["engagements"].by("hou_name")
    problems = [(r, f"billable is {r['hou_billable']} but {r['hou_engagement']} says otherwise")
                for r in data["time_entries"]
                if r["hou_billable"] != engagements[r["hou_engagement"]]["hou_billable"]]
    assert not problems, report(data["time_entries"], problems)


def test_hou_12_submitted_timesheets_have_time_entries(data):
    used = data["time_entries"].values("hou_timesheet")
    problems = [(r, f"{r['hou_status']} with no time entries")
                for r in data["timesheets"] if r["hou_status"] != "Draft" and r["hou_name"] not in used]
    assert not problems, report(data["timesheets"], problems)


def test_hou_13_verified_certifications_expire_after_their_validity(data):
    catalogue, problems = data["certifications"].by("hou_name"), []
    for r in data["consultant_certifications"]:
        if r["hou_verified"] != "Yes":
            continue
        months = int(catalogue[r["hou_certification"]]["hou_validitymonths"])
        expected = add_months(day(r["hou_achieveddate"]), months).isoformat() if months else ""
        if r["hou_expirydate"] != expected:
            problems.append((r, f"expiry is '{r['hou_expirydate']}', expected '{expected}'"))
    assert not problems, report(data["consultant_certifications"], problems)


def test_hou_14_passed_certifications_have_an_achieved_date(data):
    problems = [(r, "Passed without an achieved date") for r in data["consultant_certifications"]
                if r["hou_status"] == "Passed" and not r["hou_achieveddate"]]
    assert not problems, report(data["consultant_certifications"], problems)


@pytest.mark.parametrize("table, column", [
    pytest.param("consultants", "hou_skillsreviewed", marks=DEF_001),
    ("consultant_skills", "hou_lastused"),
    pytest.param("consultant_certifications", "hou_achieveddate", marks=DEF_001),
    ("time_entries", "hou_date"),
])
def test_hou_15_past_events_are_not_after_the_freeze_date(data, table, column):
    problems = [(r, f"{column} {r[column]} is after {FREEZE_DATE}")
                for r in data[table] if r[column] and day(r[column]) > FREEZE_DATE]
    assert not problems, report(data[table], problems)


def test_hou_16_clients_are_only_the_two_demo_clients(data):
    assert data["clients"].values("hou_name") == {"Meridian Bank", "Solenne Biosciences"}
