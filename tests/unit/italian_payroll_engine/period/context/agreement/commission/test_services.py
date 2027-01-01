"""The commission terms installed on the agreement for one run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    BonusEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.period.context.agreement.commission.services import (
    with_commission_pay,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Level

_CCNL = load_ccnl("commercio-confcommercio")
_COMPETENCE = date(2026, 3, 1)
_FIXED = Decimal(900)
_SALES = BonusEvent(date(2026, 3, 5), Decimal(100), kind="commission")


def _request(
    *,
    run: PayrollRun | None = None,
    part_time: bool = False,
    absences: tuple[SicknessEpisode | PaternityLeaveEvent, ...] = (),
    days_without_commissions: frozenset[date] = frozenset(),
) -> PeriodCalculationRequest:
    """Build a March request for a level OV1 sales worker.

    Returns:
        The request with €900 fixed pay and €100 in sales commissions.
    """
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id="commercio-confcommercio",
        level_code="OV1",
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        run=run,
        commission=CommissionFacts(
            fixed_part=_FIXED, twelve_month_average=Decimal(260)
        ),
        weekly_hours=WeeklyHours(Decimal(20)) if part_time else None,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        events=(_SALES, *absences),
        days_without_commissions=days_without_commissions,
    )


def _guarantee_allowances(level: Level) -> dict[str, tuple[Decimal, bool]]:
    """Read the top-ups installed on the level.

    Returns:
        The amount and TFR relevance of each guarantee line, keyed by its code.
    """
    return {
        a.code: (a.monthly.value_at(_COMPETENCE), a.tfr_relevant)
        for a in level.fixed_allowances
        if a.code in {"commission_guarantee", "commission_guarantee_absence"}
    }


@pytest.mark.parametrize(
    ("run", "part_time", "top_up"),
    [
        pytest.param(None, False, "246.35", id="implicit-regular"),
        pytest.param(
            PayrollRun.regular(2026, 3), False, "246.35", id="explicit-regular"
        ),
        pytest.param(PayrollRun.regular(2026, 3), True, "73.18", id="half-time"),
        pytest.param(PayrollRun.adjustment(2026, 3), False, None, id="adjustment"),
    ],
)
def test_only_regular_runs_top_up_the_agreed_fixed_pay(
    run: PayrollRun | None, part_time: bool, top_up: str | None
) -> None:
    """Art. 221: 105% of €1,187 less €900, at the worked fraction, less €100 sales.

    This is €246.35 at full time and €73.175 (rounded to €73.18) at half time.
    The fixed monthly rate stays €900; an adjustment does not pay the top-up.
    """
    request = _request(run=run, part_time=part_time)

    level = with_commission_pay(_CCNL, request, _COMPETENCE).level_by_code("OV1")

    assert level.base_salary.value_at(_COMPETENCE) == Decimal(900)
    expected = (
        {} if top_up is None else {"commission_guarantee": (Decimal(top_up), True)}
    )
    assert _guarantee_allowances(level) == expected


def test_a_day_without_paid_commissions_only_reduces_the_tfr_guarantee() -> None:
    """€260 / 26 gives €10 per day: one paid day, two days credited for TFR.

    Reduce the €246.35 guarantee by €10 in cash and €20 in TFR. The March
    sick day is paid with commissions; the paternity day has no prior base.
    February's sick day does not belong to this guarantee.
    """
    paternity = date(2026, 3, 3)
    request = _request(
        absences=(
            SicknessEpisode("sick", date(2026, 2, 28), date(2026, 3, 2)),
            PaternityLeaveEvent((paternity,)),
        ),
        days_without_commissions=frozenset({paternity}),
    )

    level = with_commission_pay(_CCNL, request, _COMPETENCE).level_by_code("OV1")

    assert _guarantee_allowances(level) == {
        "commission_guarantee": (Decimal("226.35"), True),
        "commission_guarantee_absence": (Decimal("10.00"), False),
    }
