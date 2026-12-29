"""Cooperative sociali art. 57-58: pronta disponibilità and nights in the structure.

Art. 58: EUR 1.55 an hour on turns of 4 to 12 hours, a 12-hour turn
12 * 1.55 = 18.60, a 4-hour turn 4 * 1.55 = 6.20.  Art. 57 b: EUR 20 for
each night with 7 hours of standby between 24:00 and 07:00, three nights
60.00.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import StandbyEvent, StandbyKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _run(*events: StandbyEvent, ccnl_id: str = "cooperative-sociali") -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl_id,
            level_code="D2" if ccnl_id == "cooperative-sociali" else "D",
            opening_state=PeriodState.zero(),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _standby(result: PeriodResult) -> list[Decimal | None]:
    return [d.amount for d in result.decisions if d.capability == "standby"]


@pytest.mark.census("cooperative-sociali")
def test_turns_and_nights_pay_the_ccnl_amounts() -> None:
    """A 4-hour turn 6.20, a 12-hour turn 18.60, three nights 60.00."""
    result = _run(
        StandbyEvent(date(2026, 3, 5), StandbyKind.HOURS, Decimal(4)),
        StandbyEvent(date(2026, 3, 6), StandbyKind.HOURS, Decimal(12)),
        StandbyEvent(date(2026, 3, 7), StandbyKind.NIGHT, Decimal(3)),
    )
    assert _standby(result) == [Decimal("6.20"), Decimal("18.60"), Decimal("60.00")]


def test_the_night_cites_its_own_clause() -> None:
    """The night decision cites art. 57, the turns art. 58."""
    result = _run(
        StandbyEvent(date(2026, 3, 5), StandbyKind.HOURS, Decimal(4)),
        StandbyEvent(date(2026, 3, 7), StandbyKind.NIGHT, Decimal(1)),
    )
    sections = [
        d.source.section
        for d in result.decisions
        if d.capability == "standby" and d.source is not None
    ]
    assert [str(s).split(" - ")[0] for s in sections] == ["Art. 58", "Art. 57"]


def test_a_night_with_calls_is_rejected() -> None:
    """The work of a call is overtime of art. 53, reported with its own event."""
    with pytest.raises(MissingRuleError, match="flat amount for a night"):
        _run(StandbyEvent(date(2026, 3, 7), StandbyKind.NIGHT, Decimal(1), calls=1))


def test_a_ccnl_without_a_night_rate_rejects_the_night() -> None:
    """Sanità privata pays turns only: a night of standby has no amount."""
    with pytest.raises(MissingRuleError, match="flat amount for a night"):
        _run(
            StandbyEvent(date(2026, 3, 7), StandbyKind.NIGHT, Decimal(1)),
            ccnl_id="sanita-privata-aiop-aris",
        )
