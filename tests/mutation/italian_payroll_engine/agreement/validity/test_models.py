"""Tests for validity window date boundaries."""

from datetime import date

from italian_payroll_engine.agreement.validity.models import ValidityWindow


def test_window_excludes_day_before_start() -> None:
    """A date before the first day is outside the window."""
    window = ValidityWindow(date(2024, 1, 2), date(2024, 1, 4))
    assert not window.covers(date(2024, 1, 1))


def test_window_includes_first_day() -> None:
    """The first day is included in a bounded window."""
    window = ValidityWindow(date(2024, 1, 2), date(2024, 1, 4))
    assert window.covers(date(2024, 1, 2))


def test_window_includes_last_day() -> None:
    """The last day is included in a bounded window."""
    window = ValidityWindow(date(2024, 1, 2), date(2024, 1, 4))
    assert window.covers(date(2024, 1, 4))


def test_window_excludes_day_after_end() -> None:
    """A date after the last day is outside the window."""
    window = ValidityWindow(date(2024, 1, 2), date(2024, 1, 4))
    assert not window.covers(date(2024, 1, 5))


def test_open_window_covers_later_day() -> None:
    """An open-ended window covers dates after its first day."""
    window = ValidityWindow(date(2024, 1, 2))
    assert window.covers(date(2025, 1, 1))
