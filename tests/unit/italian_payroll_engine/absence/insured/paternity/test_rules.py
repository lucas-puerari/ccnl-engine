"""Which paternity days INPS pays and which the CCNL adds at the employer's charge.

Twelve working days from Monday 2 March 2026 (2-6, 9-13, 16-17 March): INPS
pays the first ten (art. 27-bis D.Lgs. 151/2001: ten working days, twenty for
a multiple birth); a CCNL adding two days pays 16 and 17 March from its
effective date; a multiple birth leaves all twelve to INPS.  A day past both
has no one to pay it and is refused.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.paternity.models import (
    PaternityRules,
    statutory_days,
)
from italian_payroll_engine.absence.insured.paternity.rules import (
    employer_split,
    full_pay,
)
from italian_payroll_engine.absence.insured.rules import InsuredPay
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import PaternityLeaveEvent
from italian_payroll_engine.provenance.source.rule.models import (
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


def test_without_a_ccnl_rule_inps_pays_ten_days() -> None:
    """No added days: ten days are INPS days, an eleventh is refused."""
    assert employer_split(PaternityLeaveEvent(_DAYS[:10]), None, _MONTH) == (
        _DAYS[:10],
        (),
    )
    with pytest.raises(InvalidInputError, match="2 day"):
        employer_split(PaternityLeaveEvent(_DAYS), None, _MONTH)


def test_the_days_after_the_statutory_ones_are_the_employer_s() -> None:
    """Two added days: 16 and 17 March."""
    inps, own = employer_split(
        PaternityLeaveEvent(_DAYS), _rules(2, date(2025, 3, 1)), _MONTH
    )

    assert (inps, own) == (_DAYS[:10], _DAYS[10:12])


def test_only_the_added_days_are_the_employer_s() -> None:
    """One added day: 16 March; 17 March is past both and refused."""
    inps, own = employer_split(
        PaternityLeaveEvent(_DAYS[:11]), _rules(1, date(2025, 3, 1)), _MONTH
    )

    assert (inps, own) == (_DAYS[:10], (date(2026, 3, 16),))
    with pytest.raises(InvalidInputError, match="1 day"):
        employer_split(PaternityLeaveEvent(_DAYS), _rules(1, date(2025, 3, 1)), _MONTH)


@pytest.mark.parametrize(
    ("effective_from", "untitled"),
    [(date(2026, 3, 16), 0), (date(2026, 3, 17), 1), (date(2026, 3, 18), 2)],
)
def test_the_added_days_count_from_the_effective_date(
    effective_from: date, untitled: int
) -> None:
    """A day on the effective date is added; one before it has no title."""
    event = PaternityLeaveEvent(_DAYS)
    if untitled:
        with pytest.raises(InvalidInputError, match=f"{untitled} day"):
            employer_split(event, _rules(2, effective_from), _MONTH)
        return
    _, found = employer_split(event, _rules(2, effective_from), _MONTH)
    assert found == _DAYS[10:12]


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


def test_the_days_taken_before_come_first() -> None:
    """Six days taken in an earlier event: four more for INPS, two for the CCNL."""
    event = PaternityLeaveEvent(_DAYS[:6], days_taken_before=6)

    assert employer_split(event, _rules(2, date(2025, 3, 1)), _MONTH) == (
        _DAYS[:4],
        _DAYS[4:6],
    )
    with pytest.raises(InvalidInputError, match="1 day"):
        employer_split(
            PaternityLeaveEvent(_DAYS[:5], days_taken_before=6), None, _MONTH
        )


@pytest.mark.parametrize("before", [-1, 24, True])
def test_the_days_taken_before_are_a_count_leaving_room(before: object) -> None:
    """From zero, at most 25 days with those of the event."""
    with pytest.raises(InvalidInputError, match="days_taken_before"):
        PaternityLeaveEvent(_DAYS[:2], days_taken_before=before)  # type: ignore[arg-type]


def test_the_first_month_refuses_a_day_of_a_later_one() -> None:
    """Ten days in March and an eleventh in April: March refuses the leave."""
    event = PaternityLeaveEvent((*_DAYS[:10], date(2026, 4, 1)))
    with pytest.raises(InvalidInputError, match="1 day"):
        employer_split(event, None, _MONTH)


def test_the_refusal_names_the_days_and_the_field() -> None:
    """The message says how many days, from when, and what pays the others."""
    with pytest.raises(InvalidInputError) as raised:
        employer_split(PaternityLeaveEvent(_DAYS, days_taken_before=1), None, _MONTH)

    assert str(raised.value) == (
        "PaternityLeaveEvent: 3 day(s) from 2026-03-13 are past the 10 days INPS "
        "pays and the 0 the CCNL adds in force, counting 1 taken before: no one "
        "pays them"
    )
    assert (raised.value.field, raised.value.feature) == (
        "PaternityLeaveEvent.days",
        "paternity_leave",
    )


def test_ten_days_taken_before_leave_only_the_ccnl_days() -> None:
    """The statutory ten used up: the next days are the CCNL's, or no one's."""
    event = PaternityLeaveEvent(_DAYS[:2], days_taken_before=10)

    assert employer_split(event, _rules(2, date(2025, 3, 1)), _MONTH) == ((), _DAYS[:2])
    with pytest.raises(InvalidInputError, match="2 day"):
        employer_split(event, None, _MONTH)
    over = PaternityLeaveEvent(_DAYS[:1], days_taken_before=11)
    assert employer_split(over, _rules(2, date(2025, 3, 1)), _MONTH) == ((), _DAYS[:1])
    # Twelve before: neither INPS nor the employer owes another day.
    exhausted = PaternityLeaveEvent(_DAYS[:1], days_taken_before=12)
    with pytest.raises(InvalidInputError) as error:
        employer_split(exhausted, _rules(2, date(2025, 3, 1)), _MONTH)
    assert (error.value.feature, error.value.field) == (
        "paternity_leave",
        "PaternityLeaveEvent.days",
    )
    # Eleven before: one CCNL day left, a second day is past both.
    with pytest.raises(InvalidInputError, match="1 day"):
        employer_split(
            PaternityLeaveEvent(_DAYS[:2], days_taken_before=11),
            _rules(2, date(2025, 3, 1)),
            _MONTH,
        )


@pytest.mark.parametrize(
    ("indemnity", "owed", "added"),
    [(70, 0, 30), (70, 40, 40), (100, 0, 0), (130, 0, 0)],
    ids=["missing-pay", "more-already-owed", "nothing-missing", "inps-above-the-pay"],
)
def test_the_whole_pay_adds_what_inps_leaves_out(
    indemnity: int, owed: int, added: int
) -> None:
    """On 100 taken off: the difference, never less than what is owed already."""
    pay = InsuredPay(
        Decimal(1), Decimal(100), Decimal(indemnity), 1, integration=Decimal(owed)
    )

    brought = full_pay(pay, RuleProvenance(status=ProvenanceStatus.MISSING))

    assert brought.integration == Decimal(added)
    assert (brought.deduction, brought.indemnity) == (pay.deduction, pay.indemnity)
    assert full_pay(pay, None) == pay
