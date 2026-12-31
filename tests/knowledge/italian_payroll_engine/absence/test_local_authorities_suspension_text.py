"""Precautionary criminal-case suspension: 2022-2024 Art. 50, PDF pp. 66-67."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("funzioni-locali-aran")
_D = Decimal


@pytest.mark.parametrize(
    ("first", "last", "deduction", "gross"),
    [(10, 10, "40.07", "2011.62"), (1, 31, "1041.87", "1009.82")],
    ids=["day", "month"],
)
def test_precautionary_suspension_replaces_normal_pay(
    first: int, last: int, deduction: str, gross: str
) -> None:
    """Half of 2,019.63 is 1,009.82; 2,051.69 minus that is 1,041.87."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, first),
            _D("7.2"),
            end_date=date(2026, 3, last),
            working_days=1 if last == first else None,
            reason="criminal_case_suspension",
            ria_monthly=_D(0),
        ),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        weekly_hours=WeeklyHours(_D(36)),
        full_time_weekly_hours=WeeklyHours(_D(36)),
    )
    assert result.unpaid_absence_deduction == _D(deduction)
    assert gross_before_public_tfr(result, paid=True) == _D(gross)


def test_eligible_ria_and_family_allowance_are_not_halved() -> None:
    """A 60 RIA and 40 family benefit add 100 to March's 1,009.82."""
    first = date(2026, 3, 1)
    result = commercio_run(
        AbsenceEvent(
            first,
            _D(160),
            end_date=date(2026, 3, 31),
            reason="criminal_case_suspension",
            ria_monthly=_D(60),
        ),
        BonusEvent(first, _D(40), kind="family_allowance"),
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        weekly_hours=WeeklyHours(_D(36)),
        full_time_weekly_hours=WeeklyHours(_D(36)),
    )
    assert result.unpaid_absence_deduction == _D("981.87")
    assert gross_before_public_tfr(result, paid=True) == _D("1109.82")
