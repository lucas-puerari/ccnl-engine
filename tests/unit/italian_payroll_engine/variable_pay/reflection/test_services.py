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

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.reflection.services import (
    absence_pay,
    ferie_day_extra,
    notice_shift_pay,
    run_holiday_pay,
    run_month_pay,
    suspension_share,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ASSIV = load_ccnl("vigilanza-privata-assiv")
_CHEMICALS = load_ccnl("chimica-farmaceutica-federchimica")
_COMMERCE = load_ccnl("commercio-confcommercio")
_UNIMATICA = load_ccnl("informatica-pmi-unimatica")
_DAY = date(2026, 3, 9)
_END = date(2026, 3, 31)
_CHAIN = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
_THREE_SHIFTS = frozenset({"turno_3x7"})


def _request(
    ccnl_id: str, level: str, *, payment_date: date = date(2026, 3, 27), **facts: object
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=payment_date,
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


@pytest.mark.parametrize(
    ("bucket", "average", "amount"),
    [
        (LeaveBucket.FERIE, "216.25", 50),
        (LeaveBucket.ROL, "173", 5),
        (LeaveBucket.FERIE, "0", 0),
    ],
)
def test_rubber_shift_average_pays_the_stated_ferie_or_rol(
    bucket: LeaveBucket, average: str, amount: int
) -> None:
    """Art. 14: five ferie days use /21.625; five ROL hours use /173."""
    slug = "gomma-plastica-federazione-gomma-plastica"
    ccnl = load_ccnl(slug)
    request = _request(
        slug,
        "I",
        shift_premium_average=Decimal(average),
        events=(LeaveTakenEvent(_DAY, bucket, Decimal(5)),),
    )

    found = absence_pay(_CHAIN, ccnl, request, _END, _CHAIN, bundled_repository())

    assert {a.code: value for a, value in found.allowances} == (
        {"shift_premium_average": Decimal(amount)} if amount else {}
    )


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


def test_a_day_of_ferie_left_holds_deferred_supplementary_work() -> None:
    """ASSIV pays one twenty-sixth of the EUR 260 monthly average."""
    request = _request(
        "vigilanza-privata-assiv",
        "4",
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        supplementary_average=Decimal(260),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert ferie_day_extra(ctx) == Decimal(10)


def test_ferie_do_not_hold_stated_shift_pay_without_the_leave_clause() -> None:
    """Unimatica reflects the average in the thirteenth, not in ferie taken."""
    request = _request(
        "informatica-pmi-unimatica",
        "5",
        shift_premium_average=Decimal(100),
        events=(LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(1)),),
    )

    paid = absence_pay(_CHAIN, _UNIMATICA, request, _END, _CHAIN, bundled_repository())

    assert _added(paid) == {}


def test_the_suspension_base_leaves_out_shift_pay_excluded_from_tfr() -> None:
    """Unionchimica excludes all EUR 100 of the stated shift average."""
    request = _request(
        "chimica-affini-pmi-unionchimica", "D", shift_premium_average=Decimal(100)
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert suspension_share(ctx) == Decimal(0)


def test_the_thirteenth_holds_half_the_agreed_diaria() -> None:
    """Commercio sales operators reflect 50% of the EUR 200 monthly diaria."""
    request = _request(
        "commercio-confcommercio", "OV1", agreed_diaria_average=Decimal(200)
    )

    paid = run_month_pay(
        _CHAIN, _COMMERCE, request, RunKind.THIRTEENTH, Decimal(1), _END
    )

    assert [(a.code, amount) for a, amount in paid.allowances] == [
        ("agreed_diaria", Decimal(100))
    ]


def test_the_thirteenth_holds_the_stated_shift_average() -> None:
    """Unimatica includes the entire stated EUR 100 in a full thirteenth."""
    request = _request(
        "informatica-pmi-unimatica", "5", shift_premium_average=Decimal(100)
    )

    paid = run_month_pay(
        _CHAIN, _UNIMATICA, request, RunKind.THIRTEENTH, Decimal(1), _END
    )

    assert _added(paid) == {"shift_premium_average": (Decimal(100), True)}


def test_the_thirteenth_spreads_shift_pay_over_its_matured_months() -> None:
    """EUR 180 (18% of 1,000) times two shift months over three accrued months."""
    request = _request(
        "chimica-farmaceutica-federchimica",
        "C3",
        roles=_THREE_SHIFTS,
        thirteenth_shift_months=2,
    )

    paid = run_month_pay(
        _CHAIN, _CHEMICALS, request, RunKind.THIRTEENTH, Decimal("0.25"), _END
    )

    assert _added(paid) == {"shift_average": (Decimal(120), True)}


def test_the_producer_thirteenth_uses_the_minimum_at_competence() -> None:
    """The March level 4 minimum (1,418.88) beats EUR 1,000 of commissions."""
    request = _request(
        "vigilanza-privata-assiv",
        "4",
        payment_date=date(2026, 4, 10),
        roles=frozenset({"produttore_esattore"}),
        commission=CommissionFacts(year_average=Decimal(1000)),
    )

    paid = run_month_pay(_CHAIN, _ASSIV, request, RunKind.THIRTEENTH, Decimal(1), _END)

    assert paid.base == Decimal("1418.88")


def test_the_thirteenth_holds_commissions_from_its_own_window() -> None:
    """Commercio reflects the calendar-year average of 120, not the trailing 80."""
    request = _request(
        "commercio-confcommercio",
        "4",
        commission=CommissionFacts(
            year_average=Decimal(120), twelve_month_average=Decimal(80)
        ),
    )

    paid = run_month_pay(
        _CHAIN, _COMMERCE, request, RunKind.THIRTEENTH, Decimal(1), _END
    )

    assert _added(paid) == {"commission_average": (Decimal(120), True)}


def test_the_ferie_carry_the_allowance_of_the_year_before() -> None:
    """Funzioni locali 2025-2027 art. 30 c. 1-bis: 5 x 1,200/312, out of the TFR."""
    ccnl = load_ccnl("funzioni-locali-aran")
    request = _request(
        "funzioni-locali-aran",
        "ISTRUTTORI",
        events=(LeaveTakenEvent(date(2027, 3, 8), LeaveBucket.FERIE, Decimal(5)),),
        prior_year_work_allowances=Decimal(1200),
    )
    paid = absence_pay(
        _CHAIN, ccnl, request, date(2027, 3, 31), _CHAIN, bundled_repository()
    )
    assert _added(paid) == {"ferie_prior_year_allowance": (Decimal("19.23"), False)}


def test_the_ferie_taken_hold_the_commissions_of_the_role() -> None:
    """Chimica art. 13: EUR 500 a month over 21.875 is 22.86 for one day."""
    request = _request(
        "chimica-farmaceutica-federchimica",
        "C3",
        roles=frozenset({"operatore_vendita"}),
        commission=CommissionFacts(twelve_month_average=Decimal(500)),
        events=(LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(1)),),
    )
    paid = absence_pay(_CHAIN, _CHEMICALS, request, _END, _CHAIN, bundled_repository())
    assert _added(paid) == {"commission_average": (Decimal("22.86"), True)}


@pytest.mark.parametrize(
    ("ccnl_id", "level", "facts", "share"),
    [
        (
            "informatica-pmi-unimatica",
            "5",
            {"shift_premium_average": Decimal(100)},
            100,
        ),
        (
            "commercio-confcommercio",
            "4",
            {"commission": CommissionFacts(twelve_month_average=Decimal(500))},
            500,
        ),
    ],
    ids=["shift-premiums", "commissions"],
)
def test_the_suspension_base_adds_the_pay_that_enters_the_tfr(
    ccnl_id: str, level: str, facts: dict[str, object], share: int
) -> None:
    """Art. 2120 c. 3 c.c.: the days away count the pay they would have had."""
    request = _request(ccnl_id, level, **facts)  # type: ignore[arg-type]
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert suspension_share(ctx) == Decimal(share)
