"""The dates of the awaiting-source issues, read from their text."""

from __future__ import annotations

import json
from datetime import date
from typing import TYPE_CHECKING, Any

import pytest

from scripts.tracking.awaiting.report import due, expected, main, render

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("body", "day"),
    [
        ("**Expected:** by 31 January 2027.", date(2027, 1, 31)),
        ("**Expected:** mid-January 2027 (index of December 2026)", date(2027, 1, 31)),
        ("Intro\n\nNext check: June 2027, or when published.", date(2027, 6, 30)),
        ("**Expected:** by 5 March 2027; guidance by 31 May 2027", date(2027, 3, 5)),
        ("**Expected:** 31 February 2027", None),
        ("**Expected:** when the parties meet", None),
        ("Signed on 9 November 2026.", None),
        ("", None),
    ],
)
def test_the_first_date_of_the_line_counts(body: str, day: date | None) -> None:
    """A month alone is its last day; a date elsewhere in the text is not one."""
    assert expected(body) == day


def test_an_issue_is_due_the_day_after_its_date() -> None:
    """Oldest date first; an issue without a text is never due."""
    issues: list[dict[str, Any]] = [
        {"number": 3, "body": "Expected: 2 January 2027"},
        {"number": 1, "body": "Expected: 1 January 2027"},
        {"number": 2, "body": None},
    ]

    assert due(issues, date(2027, 1, 2)) == [(1, date(2027, 1, 1))]
    assert [n for n, _ in due(issues, date(2027, 1, 3))] == [1, 3]


def test_the_command_lists_the_late_and_counts_the_undated(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The list is what the issue shows; the rest goes to the log."""
    path = tmp_path / "open.json"
    issues = [
        {"number": 1, "body": "Expected: 1 January 2027"},
        {"number": 2, "body": "no date"},
    ]
    path.write_text(json.dumps(issues), encoding="utf-8")

    assert main([str(path), "--today", "2027-02-01"]) == 0
    printed = capsys.readouterr()
    assert "- #1: expected by 2027-01-01" in printed.out
    assert "1 without a date: #2" in printed.err
    assert not render([])
