"""Loads Houston's demo data (the CSVs in its data folder) for the offline suite.

Where the data comes from, in this order:
  1. the HOUSTON_DIR environment variable (used by CI)
  2. a houston folder next to ground-control, as on the project laptop
"""
import csv
import os
from datetime import date
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]


def houston_dir() -> Path:
    configured = os.environ.get("HOUSTON_DIR")
    return Path(configured).resolve() if configured else REPO_ROOT.parent / "houston"


class Table(list):
    """The rows of one CSV, each a dict with its line number under '_line'."""

    def __init__(self, path: Path):
        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            super().__init__({**row, "_line": reader.line_num} for row in reader)
            self.columns = reader.fieldnames
        self.name = path.name

    def values(self, column: str) -> set:
        return {row[column] for row in self}

    def by(self, column: str) -> dict:
        return {row[column]: row for row in self}


@pytest.fixture(scope="session")
def data():
    folder = houston_dir() / "data"
    if not folder.is_dir():
        pytest.exit(f"Houston's data folder was not found at {folder}. "
                    "Clone Houston next to ground-control or set HOUSTON_DIR.", returncode=2)
    return {path.stem: Table(path) for path in folder.glob("*.csv")}


def day(text: str) -> date:
    return date.fromisoformat(text)


def report(table: Table, problems: list) -> str:
    """Failure message that names the file and line of every bad row."""
    return "\n" + "\n".join(f"{table.name}:{row['_line']}: {why}" for row, why in problems)
