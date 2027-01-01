"""The missing average of the shift premiums of a worker on shifts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.posting.services import (
    SundayHoliday,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.shift import rules
from italian_payroll_engine.employment.fact.shift.rules import (
    SHIFT_AVERAGE_FACT,
    shift_average_issue,
)
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    NightShiftEvent,
    NoticeIndemnityEvent,
    PaternityLeaveEvent,
    PollingDutyEvent,
    ShiftWorkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
    from italian_payroll_engine.period.context.services import RunContext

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
    closes: bool = False,
    ccnl: str = "informatica-pmi-unimatica",
    roles: frozenset[str] = frozenset(),
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=kind,
            closes_employment=closes,
            contract=SimpleNamespace(ccnl=load_ccnl(ccnl)),
            settlements=tuple(
                SimpleNamespace(kind=which, accrued=Decimal(months))
                for which, months in ratei
            ),
            request=SimpleNamespace(
                weekly_shifts=weekly,
                qualifying_shifts=qualifying,
                shift_premium_average=average,
                events=events,
                held_roles=roles,
            ),
        ),
    )


_JUNE = RunKind.REGULAR
_ROTAS = ("ciclo_continuo", "turno_2x7", "turno_3x7", "turno_semicontinuo")
_HOLDING = (
    GenderViolenceLeaveEvent((_DAY,)),
    MaternityLeaveEvent(_DAY, _DAY),
    NoticeIndemnityEvent(_DAY),
    PaternityLeaveEvent((_DAY,)),
    PollingDutyEvent((_DAY,)),
    SicknessEpisode("ill", _DAY, _DAY),
    WorkInjuryEvent(_DAY, _DAY),
)


@pytest.fixture(autouse=True)
def _nothing_of_the_month(monkeypatch: pytest.MonkeyPatch) -> None:
    """Neither a holiday on a Sunday nor lapsed permits, unless a test says so."""
    monkeypatch.setattr(rules, "pays_lapsed_permits", lambda _: False)
    monkeypatch.setattr(rules, "sunday_holiday", lambda _: SundayHoliday())


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(),
        _ctx(weekly=None, qualifying=True),
        _ctx(weekly=None, events=(object(), _shift(regular=None))),
        _ctx(weekly=None, events=(_shift(regular=True),)),
        _ctx(weekly=None, events=(_night(regular=True),)),
        *(
            _ctx(weekly=None, roles=frozenset({"operaio_viaggiante", role}))
            for role in _ROTAS
        ),
        _ctx(_JUNE, ratei=((_THIRTEENTH, 6),)),
        _ctx(_JUNE, ratei=((_FOURTEENTH, 6), (_THIRTEENTH, 1))),
        _ctx(_JUNE, closes=True),
        *(_ctx(_JUNE, events=(object(), event)) for event in _HOLDING),
    ],
    ids=[
        "weekly",
        "rotation",
        "a-shift",
        "regular",
        "night",
        *_ROTAS,
        "ratei",
        "both-ratei",
        "the-end",
        *(type(event).__name__ for event in _HOLDING),
    ],
)
def test_a_worker_on_shifts_is_asked(ctx: RunContext) -> None:
    """A missing fact that stops the payment, on each run that pays the average."""
    issue = shift_average_issue(ctx)

    assert issue is not None
    assert issue.code == "shift_premium_average_unknown"
    assert issue.capability == "base_salary"
    assert issue.fact == SHIFT_AVERAGE_FACT == "shift_premium_average"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks is True
    assert issue.message == (
        "the worker is on shifts and the tredicesima, the paid absences, the holidays "
        "on a Sunday and the end of the employment hold the average of the shift "
        "premiums, which is not stated: the run pays none; state "
        "PeriodFacts.shift_premium_average, zero for none"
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
        _ctx(weekly=None, roles=frozenset({"guardiano"})),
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
        "another-role",
        "day-worker",
        "occasional",
        "a-night",
    ],
)
def test_nothing_is_asked(ctx: RunContext) -> None:
    """Stated, not owed, or no sign of shifts."""
    assert shift_average_issue(ctx) is None


def test_the_ferie_taken_ask_nothing() -> None:
    """The caller states the shifts of those days."""
    ferie = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(1))

    assert shift_average_issue(_ctx(_JUNE, events=(ferie,))) is None


def test_the_month_of_a_payment_asks_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """The permits past their deadline, and a holiday on a Sunday."""
    monkeypatch.setattr(rules, "pays_lapsed_permits", lambda _: True)
    assert shift_average_issue(_ctx(_JUNE)) is not None

    monkeypatch.setattr(rules, "pays_lapsed_permits", lambda _: False)
    paid = SundayHoliday(items=(cast("FixedAllowanceEarning", object()),))
    monkeypatch.setattr(rules, "sunday_holiday", lambda _: paid)
    assert shift_average_issue(_ctx(_JUNE)) is not None
