"""The unpaid absences the hourly terms of a run hold together.

The hours of several absences on one date share its day, so each is priced with
the others in view; one with the caller's rate is priced already.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.working_time.hourly.services import hourly_terms
from tests.mutation.italian_payroll_engine.working_time.category.builders import (
    TERME,
    WEEKDAY,
    context,
)


def test_the_run_holds_its_absences_without_a_rate() -> None:
    """Of an absence, one at 9.00 an hour and a bonus, the first alone."""
    plain = AbsenceEvent(WEEKDAY, Decimal(3))
    priced = AbsenceEvent(WEEKDAY, Decimal(2), hourly_rate=Decimal(9))
    bonus = BonusEvent(WEEKDAY, Decimal(100))

    assert hourly_terms(context(TERME, "4", plain, priced, bonus)).absences == (plain,)


def test_a_run_without_absences_holds_none() -> None:
    """A bonus alone leaves the tuple empty."""
    bonus = BonusEvent(WEEKDAY, Decimal(100))

    assert hourly_terms(context(TERME, "4", bonus)).absences == ()
