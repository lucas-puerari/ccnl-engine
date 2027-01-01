"""The variable elements the institutes of a run, a leave and a notice hold.

ASSIV art. 61 and 108 defer the supplementary work and the night and risk
allowances to the extra months; Chimica pays a three-shift cycle of the whole
week 18% of the pay; its operatore di vendita keeps the average commissions in
the ferie.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.reflection.services import (
    absence_pay,
    ferie_day_extra,
    notice_shift_pay,
    run_holiday_pay,
    run_month_pay,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ASSIV = load_ccnl("vigilanza-privata-assiv")
_CHEMICALS = load_ccnl("chimica-farmaceutica-federchimica")
_DAY = date(2026, 3, 9)
_END = date(2026, 3, 31)
_CHAIN = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
_THREE_SHIFTS = frozenset({"turno_3x7"})


def _request(ccnl_id: str, level: str, **facts: object) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl_id,
        level_code=level,
        **facts,  # type: ignore[arg-type]
    )


def _ctx(request: PeriodCalculationRequest) -> RunContext:
    context = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=_CHEMICALS, tctx=SimpleNamespace(competence=_END)
        ),
        request=request,
        regular_chain=_CHAIN,
    )
    return cast("RunContext", context)


def _added(chain: MonthlyPayChain) -> dict[str, tuple[Decimal, bool]]:
    return {a.code: (amount, a.tfr_relevant) for a, amount in chain.allowances}


def test_the_extra_month_holds_the_deferred_averages() -> None:
    """The supplementary work enters the TFR base, the GPG allowances do not."""
    request = _request(
        "vigilanza-privata-assiv",
        "4",
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        supplementary_average=Decimal(100),
        thirteenth_presence_average=Decimal(40),
    )
    paid = run_month_pay(_CHAIN, _ASSIV, request, RunKind.THIRTEENTH, Decimal(1), _END)

    assert _added(paid) == {
        "supplementary_average": (Decimal(100), True),
        "thirteenth_presence_average": (Decimal(40), False),
    }


def test_the_ferie_hold_the_deferred_supplementary_work() -> None:
    """One day of ferie of 260 a month over 26; the permits hold none."""
    request = _request(
        "vigilanza-privata-assiv",
        "4",
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        supplementary_average=Decimal(260),
        events=(
            LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(1)),
            LeaveTakenEvent(_DAY, LeaveBucket.ROL, Decimal(8)),
        ),
    )
    paid = absence_pay(_CHAIN, _ASSIV, request, _END, _CHAIN, bundled_repository())

    assert _added(paid) == {"supplementary_average": (Decimal(10), True)}


def test_a_day_of_ferie_left_holds_the_commissions_of_the_role() -> None:
    """The average over the divisor of the ferie, for one day."""
    work = _CHEMICALS.work_rules
    assert work is not None
    assert work.leave_rules is not None
    basis = work.leave_rules.for_roles(frozenset({"operatore_vendita"})).termination
    assert basis is not None
    assert basis.ferie_divisor is not None
    request = _request(
        "chimica-farmaceutica-federchimica",
        "C3",
        roles=frozenset({"operatore_vendita"}),
        commission=CommissionFacts(twelve_month_average=Decimal(500)),
    )

    assert ferie_day_extra(_ctx(request)) == Decimal(500) / basis.ferie_divisor


def test_the_notice_leaves_out_of_the_extra_months_all_but_the_thirteenth() -> None:
    """18% of 1,000 a month; of two extra months the thirteenth holds it."""
    request = _request("chimica-farmaceutica-federchimica", "C3", roles=_THREE_SHIFTS)

    assert notice_shift_pay(_ctx(request), _CHAIN, Decimal(14)) == (
        Decimal(180),
        Decimal(180),
    )


def test_a_holiday_on_a_sunday_pays_the_premium_of_the_cycle() -> None:
    """18% of 1,000, with no commissions and no stated average."""
    request = _request("chimica-farmaceutica-federchimica", "C3", roles=_THREE_SHIFTS)

    assert run_holiday_pay(_ctx(request)) == Decimal(180)
