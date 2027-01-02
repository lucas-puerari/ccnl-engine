"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 43, pp. 59 and 61."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

_CCNL = "sanita-privata-aiop-aris"
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_a_certified_therapy_day_pays_the_daily_quota_past_day_365() -> None:
    """One certified 2 March therapy day pays 1,506.44 / 26 = 57.94, not zero."""
    day = date(2026, 3, 2)
    prior = SicknessEpisode("prior", date(2025, 1, 1), date(2025, 12, 31))
    empty = PeriodState.zero()
    opening = replace(
        empty,
        accrual=replace(
            empty.accrual,
            sickness_episodes=(prior,),
            sickness_known_from=date(2020, 1, 1),
        ),
    )
    for days, pay in [((), "0.00"), ((day,), "57.94")]:
        event = SicknessEpisode("new", day, day, excluded_comporto_days=days)
        result = commercio_run(
            event,
            ccnl_id=_CCNL,
            level_code="A1",
            category=WorkerCategory.IMPIEGATO,
            opening=opening,
        )
        (decision,) = (d for d in result.decisions if d.capability == "sickness")
        assert decision.amount == Decimal(pay)


@pytest.mark.parametrize(
    "event",
    [
        SicknessEpisode("ongoing", date(2025, 3, 1), date(2026, 3, 3)),
        WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 13)),
    ],
    ids=["sickness", "injury"],
)
def test_job_protected_absence_credits_ordinary_pay_for_tfr(event: WorkEvent) -> None:
    """The March A1 TFR base is 1,506.44, not the cash wage or insurer benefit."""
    result = commercio_run(
        event, ccnl_id=_CCNL, level_code="A1", category=WorkerCategory.IMPIEGATO
    )
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    assert decision.inputs["base"] == Decimal("1506.44")


def test_approved_unpaid_leave_after_hospital_protection_deducts_ordinary_pay() -> None:
    """Art. 43 p. 58: after day 600, three certified absence days cost 3 x 57.94.

    This is employee-requested leave during a continued admission, not a
    paid illness or a fresh extension of the 365-day pay entitlement.
    """
    leave = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(18),
        end_date=date(2026, 3, 12),
        working_days=3,
        no_pay_due=True,
        reason="hospital_relapse_unpaid_leave",
    )
    result = commercio_run(leave, ccnl_id=_CCNL, level_code="A1", full_time_week_days=6)
    assert result.unpaid_absence_deduction == Decimal("173.82")
    assert result.paid_gross == Decimal("1332.62")
