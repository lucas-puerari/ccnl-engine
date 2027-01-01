"""The pay share of the diaria average in the pay chains of a run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    PollingDutyEvent,
    StudyPermitEvent,
)
from italian_payroll_engine.leave.inputs import ferie_days_taken
from italian_payroll_engine.leave.study.models import StudyPermitKind
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.variable_pay.day_off.rules import day_off_pay
from italian_payroll_engine.variable_pay.travel.agreed.services import (
    absence_pay,
    month_pay,
    request_pay_share,
    run_month_pay,
    run_pay_share,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("commercio-confcommercio")

_CCNL = load_ccnl("commercio-confcommercio")
_CHAIN = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
_DAY = date(2026, 3, 9)


def _taken(days: str, bucket: LeaveBucket = LeaveBucket.FERIE) -> LeaveTakenEvent:
    return LeaveTakenEvent(_DAY, bucket, Decimal(days))


def _request(
    *events: object,
    average: str = "1000.01",
    half_time: bool = False,
    days: str | None = None,
    level: str = "OV1",
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            level_code=level,
            roles=None,
            held_roles=frozenset(),
            agreed_diaria_average=Decimal(average),
            agreed_diaria_days=None if days is None else Decimal(days),
            events=events,
            weekly_hours=WeeklyHours(Decimal(20)) if half_time else None,
            full_time_weekly_hours=WeeklyHours(Decimal(40)) if half_time else None,
        ),
    )


def _added(chain: MonthlyPayChain) -> list[Decimal]:
    return [amount for _, amount in chain.allowances]


def _leave(ccnl: CCNL, **changes: object) -> CCNL:
    work = ccnl.work_rules
    assert work is not None
    changed = work.model_copy(update=changes)
    return ccnl.model_copy(update={"work_rules": changed})


def test_only_the_ferie_count() -> None:
    """Two and a half days of ferie; the permits and other events are out."""
    events = (_taken("2"), _taken("8", LeaveBucket.ROL), _taken("0.5"), object())

    assert ferie_days_taken(events) == Decimal("2.5")
    assert ferie_days_taken(()) == Decimal(0)


def test_a_month_holds_the_share_rounded() -> None:
    """500.005 is 500.01 in an extra month; the indemnities read it unrounded."""
    request = _request()
    ctx = cast(
        "RunContext",
        SimpleNamespace(contract=SimpleNamespace(ccnl=_CCNL), request=request),
    )

    assert _added(month_pay(_CHAIN, _CCNL, request)) == [Decimal("500.01")]
    assert request_pay_share(_CCNL, request) == Decimal("500.005")
    assert run_pay_share(ctx) == Decimal("500.005")


@pytest.mark.parametrize("kind", list(RunKind))
def test_only_the_extra_months_pay_a_month_of_it(kind: RunKind) -> None:
    """The regular month pays the diaria itself."""
    chain = run_month_pay(_CHAIN, _CCNL, _request(), kind)

    if kind in {RunKind.THIRTEENTH, RunKind.FOURTEENTH}:
        assert _added(chain) == [Decimal("500.01")]
    else:
        assert chain is _CHAIN


def _pay(ccnl: CCNL, request: PeriodCalculationRequest) -> MonthlyPayChain:
    return absence_pay(_CHAIN, ccnl, request, _DAY)


def test_a_day_is_a_26th_and_an_hour_a_168th() -> None:
    """The days and the hours of the month are paid together, rounded once.

    500.005 a month: 3 days of ferie, one of permit and two of rest after a
    poll are 6 / 26 = 115.3858; 8 hours of ROL and 4 of study 12 / 168 =
    35.7146; 151.1004 in all.  A half-time hour is an 84th: 186.8150.
    """
    events = (
        _taken("3"),
        _taken("1", LeaveBucket.GIORNATE_PERMESSO),
        PollingDutyEvent((_DAY, date(2026, 3, 10)), compensatory_rest=True),
        PollingDutyEvent((date(2026, 3, 22),), compensatory_rest=False),
        _taken("8", LeaveBucket.ROL),
        StudyPermitEvent(_DAY, StudyPermitKind.EXAM_PREPARATION, Decimal(4)),
        object(),
    )

    assert _added(_pay(_CCNL, _request(*events))) == [Decimal("151.10")]
    assert _added(_pay(_CCNL, _request(*events, half_time=True))) == [Decimal("186.82")]
    assert _added(_pay(_CCNL, _request(_taken("3")))) == [Decimal("57.69")]


def test_the_days_without_an_event_are_stated() -> None:
    """Two holidays: 2 x 500.005 / 26 = 38.46; with three of ferie 5 / 26 = 96.15."""
    assert _added(_pay(_CCNL, _request(days="2"))) == [Decimal("38.46")]
    assert _added(_pay(_CCNL, _request(_taken("3"), days="2"))) == [Decimal("96.15")]
    assert _pay(_CCNL, _request(days="0")) is _CHAIN


def test_the_days_of_a_level_without_a_diaria_are_rejected() -> None:
    """Level 4 has no agreed diaria; zero days state none."""
    with pytest.raises(InvalidInputError) as raised:
        _pay(_CCNL, _request(average="0", days="1", level="4"))

    assert str(raised.value) == (
        "level 4 of commercio-confcommercio has no agreed diaria "
        "that is part of the pay"
    )
    assert raised.value.field == "PeriodFacts.agreed_diaria_days"
    assert raised.value.feature == "travel_allowance"
    share = SimpleNamespace(**vars(_request(days="0", level="4")))
    share.agreed_diaria_average = None
    assert _pay(_CCNL, cast("PeriodCalculationRequest", share)) is _CHAIN


def test_no_day_no_share_or_no_divisor_adds_nothing() -> None:
    """The chain itself: no event, a zero average, a CCNL without the basis."""
    request = _request(_taken("3"))
    work = _CCNL.work_rules
    assert work is not None
    assert work.leave_rules is not None
    no_basis = work.leave_rules.model_copy(update={"termination": None})

    assert _pay(_CCNL, _request()) is _CHAIN
    assert _pay(_CCNL, _request(_taken("3"), average="0")) is _CHAIN
    bare = _CCNL.model_copy(update={"work_rules": None})
    with pytest.raises(InvalidInputError, match="has no agreed diaria"):
        _pay(bare, request)
    off = day_off_pay(bare, request, date(2026, 3, 1), Decimal(9), request.events)
    assert off == 0
    for ccnl in (
        _leave(_CCNL, leave_rules=None),
        _leave(_CCNL, leave_rules=no_basis),
    ):
        assert _pay(ccnl, request) is _CHAIN
