"""Contract holiday targets in a period calculation, including excluded holidays."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.holiday.rules import covered_holidays


def test_federmeccanica_target_covers_only_letter_b_national_holidays() -> None:
    """4 October is item 6 of letter b in the 2025 text; letter a stays out."""
    work = load_ccnl("metalmeccanico-federmeccanica").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    days = covered_holidays(rules, load_national_holidays(), 2027)
    assert date(2027, 10, 4) in days
    assert date(2027, 5, 1) not in days
    assert date(2027, 6, 2) not in days
    assert date(2026, 4, 25) not in days
    assert date(2026, 4, 6) in days
    assert date(2027, 1, 6) in days


def test_confcommercio_holiday_calendar_excludes_october_fourth() -> None:
    """Art. 154 omits October 4 but includes May 1, 2026."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    days = covered_holidays(work.sickness_rules, load_national_holidays(), 2026)
    assert date(2026, 5, 1) in days
    assert date(2026, 10, 4) not in days
