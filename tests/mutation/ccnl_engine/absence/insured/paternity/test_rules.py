"""Which paternity days INPS pays and which the CCNL adds at the employer's charge.

Twelve working days from Monday 2 March 2026 (2-6, 9-13, 16-17 March): INPS
pays the first ten; a CCNL adding two days pays 16 and 17 March from its
effective date; a multiple birth leaves all twelve to INPS (twenty are
statutory).
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from ccnl_engine.absence.insured.paternity.models import PaternityRules, statutory_days
from ccnl_engine.absence.insured.paternity.rules import employer_split
from ccnl_engine.events import PaternityLeaveEvent
from ccnl_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_DAYS = tuple(
    d
    for d in (date(2026, 3, 2) + timedelta(days=n) for n in range(16))
    if d.weekday() < 5
)
_MONTH = (date(2026, 3, 1), date(2026, 3, 31))


def _rules(employer_days: int, effective_from: date) -> PaternityRules:
    return PaternityRules(
        employer_days=employer_days,
        effective_from=effective_from,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


def test_without_a_ccnl_rule_inps_pays_every_day() -> None:
    """No added days: all the days of the span are INPS days."""
    assert employer_split(PaternityLeaveEvent(_DAYS), None, _MONTH) == (_DAYS, ())


def test_the_days_after_the_statutory_ones_are_the_employer_s() -> None:
    """Two added days: 16 and 17 March."""
    inps, own = employer_split(
        PaternityLeaveEvent(_DAYS), _rules(2, date(2025, 3, 1)), _MONTH
    )

    assert (inps, own) == (_DAYS[:10], _DAYS[10:12])


def test_only_the_added_days_are_the_employer_s() -> None:
    """One added day: 16 March; 17 March stays INPS's."""
    inps, own = employer_split(
        PaternityLeaveEvent(_DAYS), _rules(1, date(2025, 3, 1)), _MONTH
    )

    assert own == (date(2026, 3, 16),)
    assert inps == (*_DAYS[:10], date(2026, 3, 17))


@pytest.mark.parametrize(
    ("effective_from", "own"),
    [
        (date(2026, 3, 16), (date(2026, 3, 16), date(2026, 3, 17))),
        (date(2026, 3, 17), (date(2026, 3, 17),)),
        (date(2026, 3, 18), ()),
    ],
)
def test_the_added_days_count_from_the_effective_date(
    effective_from: date, own: tuple[date, ...]
) -> None:
    """A day on the effective date is added, one before it is not."""
    _, found = employer_split(
        PaternityLeaveEvent(_DAYS), _rules(2, effective_from), _MONTH
    )

    assert found == own


def test_a_day_outside_the_span_is_neither() -> None:
    """A run up to 16 March: the added 17 March is not in it."""
    inps, own = employer_split(
        PaternityLeaveEvent(_DAYS),
        _rules(2, date(2025, 3, 1)),
        (date(2026, 3, 1), date(2026, 3, 16)),
    )

    assert (inps, own) == (_DAYS[:10], (date(2026, 3, 16),))


def test_a_multiple_birth_keeps_twenty_days_for_inps() -> None:
    """Twelve days of a multiple birth: none is added."""
    event = PaternityLeaveEvent(_DAYS, multiple_birth=True)

    assert employer_split(event, _rules(2, date(2025, 3, 1)), _MONTH) == (_DAYS, ())
    assert (statutory_days(False), statutory_days(True)) == (10, 20)
