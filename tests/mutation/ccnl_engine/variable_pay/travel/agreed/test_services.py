"""The pay share of the diaria average in the pay chains of a run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.events import LeaveTakenEvent
from ccnl_engine.leave.inputs import ferie_days_taken
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.run.models import RunKind
from ccnl_engine.variable_pay.travel.agreed.services import (
    ferie_pay,
    month_pay,
    request_pay_share,
    run_month_pay,
    run_pay_share,
)

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("commercio-confcommercio")

_CCNL = load_ccnl("commercio-confcommercio")
_CHAIN = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
_DAY = date(2026, 3, 9)


def _taken(days: str, bucket: LeaveBucket = LeaveBucket.FERIE) -> LeaveTakenEvent:
    return LeaveTakenEvent(_DAY, bucket, Decimal(days))


def _request(
    *events: LeaveTakenEvent, average: str = "1000.01"
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            level_code="OV1", agreed_diaria_average=Decimal(average), events=events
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


def test_a_day_of_ferie_is_a_26th() -> None:
    """Three days: 3 x 500.005 / 26 = 57.69; none without days or divisor."""
    request = _request(_taken("3"))
    work = _CCNL.work_rules
    assert work is not None
    assert work.leave_rules is not None
    no_basis = work.leave_rules.model_copy(update={"termination": None})

    assert _added(ferie_pay(_CHAIN, _CCNL, request)) == [Decimal("57.69")]
    assert ferie_pay(_CHAIN, _CCNL, _request()) is _CHAIN
    for ccnl in (
        _CCNL.model_copy(update={"work_rules": None}),
        _leave(_CCNL, leave_rules=None),
        _leave(_CCNL, leave_rules=no_basis),
    ):
        assert ferie_pay(_CHAIN, ccnl, request) is _CHAIN
