"""The medical-visit bank and the distinction between an hour and a whole day."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    MedicalVisitEvent,
    SicknessEpisode,
)
from italian_payroll_engine.sickness.medical.validators import (
    check_medical_visit_overlap,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 2)


def _run(
    event: MedicalVisitEvent, *, ccnl: str = "enti-ricerca-aran", level: str = "III"
) -> PeriodResult:
    """Return the computed visit of the selected level.

    Returns:
        The payroll result for the visit.
    """
    return commercio_run(event, ccnl_id=ccnl, level_code=level)


def test_exact_bank_limit_and_one_hour_past_it() -> None:
    """12 + 6 = 18 is covered; 13 + 6 = 19 has no known paid leave."""
    covered = _run(
        MedicalVisitEvent(_DAY, used_hours=Decimal(12), daily_hours=Decimal(6))
    )
    exceeded = _run(
        MedicalVisitEvent(_DAY, used_hours=Decimal(13), daily_hours=Decimal(6))
    )
    assert covered.unpaid_absence_deduction == Decimal("108.17")
    assert exceeded.unpaid_absence_deduction == 0
    assert "medical_visit_hours_exceeded" in {i.code for i in exceeded.issues}
    assert exceeded.period_gross - exceeded.unpaid_absence_deduction == Decimal(
        "3245.41"
    )


def test_unknown_bank_hours_notice_keeps_certain_pay() -> None:
    """A protected hour has no deduction even without the historical balance."""
    result = _run(MedicalVisitEvent(_DAY, hours=Decimal(2)))
    assert result.unpaid_absence_deduction == 0
    assert "medical_visit_hours_unstated" in {i.code for i in result.issues}
    assert result.period_gross == Decimal("3245.41")
    day = _run(MedicalVisitEvent(_DAY))
    assert day.unpaid_absence_deduction == Decimal("108.17")
    assert "medical_visit_hours_unstated" in {i.code for i in day.issues}


def test_full_day_cannot_be_deducted_twice() -> None:
    """One medical day is not an unpaid absence or a second sick day."""
    day = MedicalVisitEvent(_DAY, used_hours=Decimal(0), daily_hours=Decimal(6))
    hourly = MedicalVisitEvent(_DAY, hours=Decimal(2))
    unpaid = AbsenceEvent(
        _DAY,
        Decimal(6),
        hourly_rate=Decimal(10),
        suspends_accrual=False,
        no_pay_due=False,
    )
    episode = SicknessEpisode("overlap", _DAY, _DAY)
    check_medical_visit_overlap((day,))
    check_medical_visit_overlap((hourly, episode))
    for other in (day, hourly, unpaid, episode):
        with pytest.raises(InvalidInputError):
            check_medical_visit_overlap((day, other))


def test_ineligible_level_and_agreement_dont_gain_visit_pay() -> None:
    """An absent rule and a level outside its scope cannot assert paid leave."""
    event = MedicalVisitEvent(_DAY, hours=Decimal(2), used_hours=Decimal(0))
    for agreement, level in (
        ("istruzione-ricerca-aran", "DOCENTE_SECONDARIA"),
        ("afam-aran", "DOCENTE_PRIMA_FASCIA"),
        ("commercio-confcommercio", "4"),
    ):
        result = _run(event, ccnl=agreement, level=level)
        assert "medical_visit_rule_unavailable" in {i.code for i in result.issues}
        assert result.unpaid_absence_deduction == 0


@pytest.mark.parametrize(
    ("kwargs"),
    [
        {"hours": Decimal(0)},
        {"hours": Decimal(-1)},
        {"used_hours": Decimal(-1)},
        {"daily_hours": Decimal(-1)},
        {"daily_hours": Decimal(0)},
        {"hours": Decimal(2), "daily_hours": Decimal(6)},
    ],
)
def test_invalid_visit_measure_rejected(kwargs: dict[str, Decimal]) -> None:
    """A sign or contradictory measure cannot become extra paid hours."""
    with pytest.raises(InvalidInputError):
        MedicalVisitEvent(_DAY, **kwargs)
