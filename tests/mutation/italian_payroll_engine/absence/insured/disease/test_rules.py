"""The days the job of an occupational disease is kept, and paid.

Nine months are 274 days: a disease of 1 January 2026 is paid to 1 October.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.disease.rules import (
    disease_notice,
    paid_span,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import WorkInjuryEvent

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury_models import InjuryRules

_START, _LAST = date(2026, 1, 1), date(2026, 10, 1)
_OCTOBER = (date(2026, 10, 1), date(2026, 10, 31))
_END = date(2026, 12, 31)


def _rules() -> InjuryRules:
    work = load_ccnl("edilizia-artigianato-cna").work_rules
    assert work is not None
    insured = work.insured_absence
    assert insured is not None
    assert insured.injury is not None
    return insured.injury


def _event(before: int | None) -> WorkInjuryEvent:
    return WorkInjuryEvent(_START, _END, disease_days_before=before)


@pytest.mark.parametrize(
    ("before", "last"),
    [
        (None, date(2026, 10, 31)),
        (0, _LAST),
        (1, date(2026, 9, 30)),
        (274, date(2025, 12, 31)),
    ],
    ids=["injury", "first", "one-day-before", "used-up"],
)
def test_the_days_within_the_retention(before: int | None, last: date) -> None:
    """The days of the earlier ones are taken off the 274."""
    assert paid_span(_rules(), _event(before), _OCTOBER) == (_OCTOBER[0], last)


def test_a_month_before_the_limit_is_whole() -> None:
    """The limit does not lengthen the month."""
    span = (date(2026, 3, 1), date(2026, 3, 31))
    assert paid_span(_rules(), _event(0), span) == span


def _without_limit() -> tuple[InjuryRules | None, ...]:
    rules = _rules()
    clause = rules.hourly_integration
    assert clause is not None
    bare = clause.model_copy(update={"disease_days": None})
    return (
        None,
        rules.model_copy(update={"hourly_integration": None}),
        rules.model_copy(update={"hourly_integration": bare}),
    )


@pytest.mark.parametrize("case", [0, 1, 2], ids=["no-rules", "monthly", "no-limit"])
def test_a_ccnl_without_a_limit_pays_to_the_recovery(case: int) -> None:
    """Nothing is cut and nothing is asked."""
    rules = _without_limit()[case]
    assert paid_span(rules, _event(0), _OCTOBER) == _OCTOBER
    assert disease_notice(rules, _event(None), _END) == ()


@pytest.mark.parametrize(
    ("before", "last_day", "told"),
    [
        (None, _LAST, False),
        (None, date(2026, 10, 2), True),
        (0, _END, False),
        (30, _END, False),
    ],
    ids=["last-day", "day-after", "first", "later"],
)
def test_the_notice_of_a_long_absence(
    before: int | None, last_day: date, *, told: bool
) -> None:
    """Only past the 274th day, when nobody said whether it is a disease."""
    assert bool(disease_notice(_rules(), _event(before), last_day)) is told


def test_what_the_notice_says() -> None:
    """It names the day and the fact, and does not stop the run."""
    (notice,) = disease_notice(_rules(), _event(None), _END)

    assert notice.code == "occupational_disease_unstated"
    assert notice.capability == "workplace_injury"
    assert notice.message == (
        "the CCNL keeps the job of an occupational disease, and pays it, to "
        "2026-10-01 here: the absence is paid as an injury, without that limit; for "
        "a disease state WorkInjuryEvent.disease_days_before, 0 for the first one"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.fact == "disease_days_before"
    assert not notice.blocks
