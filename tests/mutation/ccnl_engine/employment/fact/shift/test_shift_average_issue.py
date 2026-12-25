"""The missing average of the shift premiums of a worker on shifts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.employment.fact.shift.rules import (
    SHIFT_AVERAGE_FACT,
    shift_average_issue,
)
from ccnl_engine.events import NightShiftEvent, ShiftWorkEvent
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

_DAY = date(2026, 6, 15)
_THIRTEENTH, _FOURTEENTH = ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH


def _shift(*, regular: bool | None) -> ShiftWorkEvent:
    return ShiftWorkEvent(_DAY, Decimal(20), regular=regular)


def _night(*, regular: bool | None) -> NightShiftEvent:
    return NightShiftEvent(_DAY, Decimal(20), regular=regular)


def _ctx(
    kind: RunKind = RunKind.THIRTEENTH,
    *,
    weekly: int | None = 10,
    qualifying: bool | None = None,
    average: Decimal | None = None,
    events: tuple[object, ...] = (),
    ratei: tuple[tuple[ExtraMonthKind, int], ...] = (),
    ccnl: str = "informatica-pmi-unimatica",
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=kind,
            contract=SimpleNamespace(ccnl=load_ccnl(ccnl)),
            settlements=tuple(
                SimpleNamespace(kind=which, accrued=Decimal(months))
                for which, months in ratei
            ),
            request=SimpleNamespace(
                weekly_shifts=weekly,
                qualifying_shifts=qualifying,
                thirteenth_shift_average=average,
                events=events,
            ),
        ),
    )


_JUNE = RunKind.REGULAR


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(),
        _ctx(weekly=None, qualifying=True),
        _ctx(weekly=None, events=(object(), _shift(regular=None))),
        _ctx(weekly=None, events=(_shift(regular=True),)),
        _ctx(weekly=None, events=(_night(regular=True),)),
        _ctx(_JUNE, ratei=((_THIRTEENTH, 6),)),
        _ctx(_JUNE, ratei=((_FOURTEENTH, 6), (_THIRTEENTH, 1))),
    ],
    ids=["weekly", "rotation", "a-shift", "regular", "night", "ratei", "both-ratei"],
)
def test_a_worker_on_shifts_is_asked(ctx: RunContext) -> None:
    """A missing fact that stops the payment, on the runs of the tredicesima."""
    issue = shift_average_issue(ctx)

    assert issue is not None
    assert issue.code == "thirteenth_shift_average_unknown"
    assert issue.capability == "base_salary"
    assert issue.fact == SHIFT_AVERAGE_FACT == "thirteenth_shift_average"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks is True
    assert issue.message == (
        "the worker is on shifts and the tredicesima holds the average of the shift "
        "premiums of the year, which is not stated: the run pays none; state "
        "PeriodFacts.thirteenth_shift_average, zero for none"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(average=Decimal(0)),
        _ctx(average=Decimal(80)),
        _ctx(ccnl="metalmeccanico-federmeccanica"),
        _ctx(_JUNE),
        _ctx(RunKind.FOURTEENTH),
        _ctx(_JUNE, ratei=((_THIRTEENTH, 0),)),
        _ctx(_JUNE, ratei=((_FOURTEENTH, 6),)),
        _ctx(weekly=None),
        _ctx(weekly=0, qualifying=False),
        _ctx(weekly=None, events=(object(), _shift(regular=False))),
        _ctx(weekly=None, events=(_night(regular=None), _night(regular=False))),
    ],
    ids=[
        "zero",
        "stated",
        "no-clause",
        "a-month",
        "quattordicesima",
        "no-ratei",
        "ratei-of-the-other",
        "unknown",
        "day-worker",
        "occasional",
        "a-night",
    ],
)
def test_nothing_is_asked(ctx: RunContext) -> None:
    """Stated, not owed, or no sign of shifts."""
    assert shift_average_issue(ctx) is None
