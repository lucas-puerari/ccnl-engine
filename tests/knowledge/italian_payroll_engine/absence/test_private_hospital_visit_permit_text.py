"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 34 n. 8 p. 50: medical visits.

"non sono riconosciuti utili ai fini dell'erogazione delle indennità di cui
all'art. 61 e del premio di incentivazione di cui all'art. 65, salva la presenza in
servizio per almeno due ore".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import AnnualAttendance
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "sanita-privata-aiop-aris"
_RADIATION = frozenset({"radiation_risk"})
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def _visit(hours: int, working_days: int | None) -> AbsenceEvent:
    """Build an approved permit on a turn of six hours.

    Returns:
        The absence, a whole working day when it leaves less than two hours.
    """
    return AbsenceEvent(
        date(2026, 3, 10),
        Decimal(hours),
        working_days=working_days,
        reason="cup_medical_visit",
        no_pay_due=False,
        suspends_accrual=False,
    )


def _run(*events: AbsenceEvent, roles: frozenset[str] = _RADIATION) -> PeriodResult:
    """Run March 2026 at level D, 1,953.87 and 103.29 for the radiation risk.

    Returns:
        The result of the run.
    """
    return commercio_run(
        *events, ccnl_id=_CCNL, level_code="D", roles=roles, full_time_week_days=6
    )


def _tfr_base(result: PeriodResult) -> object:
    """Read the TFR decision of the month.

    Returns:
        The base of the quota.
    """
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


def test_a_whole_day_of_visit_earns_no_radiation_share() -> None:
    """103.29 / 26 = 3.97; the pay of the day stays whole, and so does the TFR base."""
    result = _run(_visit(6, 1))
    assert result.unpaid_absence_deduction == Decimal("3.97")
    assert result.paid_gross == Decimal("2053.19")
    assert _tfr_base(result) == Decimal("1953.87")
    assert _run(_visit(6, 1), roles=frozenset()).paid_gross == Decimal("1953.87")


def test_two_hours_of_service_keep_the_radiation_allowance() -> None:
    """Four hours away on a turn of six leave two of service."""
    result = _run(_visit(4, None))
    assert not result.unpaid_absence_deduction
    assert result.paid_gross == Decimal("2057.16")


@pytest.mark.parametrize(("protected", "award"), [(1, "450.00"), (0, "435.00")])
def test_a_visit_day_does_not_count_for_the_award(protected: int, award: str) -> None:
    """257 days and the visit: counted with two hours of service, else 15.00 less."""
    days = AnnualAttendance(worked_days=257, protected_days=protected)
    july = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        month=7,
        facts=PeriodFacts(annual_attendance=days),
    )
    assert july.period_gross == Decimal("1953.87") + Decimal(award)


@pytest.mark.parametrize(("days", "paid"), [(20, "41.20"), (19, "39.14")])
def test_a_visit_day_does_not_count_for_a_daily_allowance(days: int, paid: str) -> None:
    """Art. 61 c) 4: 2.06 for each day of service, the visit left out."""
    facts = PeriodFacts(presence_days=days)
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        roles=frozenset({"two_shift_scheduled_operator_a_ds"}),
        facts=facts,
    )
    assert result.period_gross == Decimal("1953.87") + Decimal(paid)
