"""The hours of a pieceworker away and the checks on the average."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    LeaveHours,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    PieceworkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import Apprentice, Permanent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.variable_pay.piecework.average.policies import (
    profit_between,
)
from italian_payroll_engine.variable_pay.piecework.average.rules import (
    check_piecework_average,
    days_away,
    hours_within,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_MON, _TUE, _WED = (date(2026, 3, day) for day in (2, 3, 4))
_FULL = Decimal(173)


@pytest.mark.parametrize(
    ("event", "days"),
    [
        (SicknessEpisode("a", _MON, _TUE), {_MON: None, _TUE: None}),
        (MaternityLeaveEvent(_MON, _TUE), {_MON: None, _TUE: None}),
        (WorkInjuryEvent(_MON, _WED), {_TUE: None, _WED: None}),
        (WorkInjuryEvent(_MON, _MON), {}),
        (PaternityLeaveEvent((_MON, _WED)), {_MON: None, _WED: None}),
        (
            GenderViolenceLeaveEvent((_MON,), (LeaveHours(_TUE, Decimal(4)),)),
            {_MON: None, _TUE: Decimal(4)},
        ),
        (LeaveTakenEvent(_MON, LeaveBucket.FERIE, Decimal(1)), {}),
    ],
    ids=["sick", "maternity", "injury", "injury-day", "paternity", "violence", "ferie"],
)
def test_the_days_of_each_suspension(
    event: WorkEvent, days: dict[date, Decimal | None]
) -> None:
    """The day of the injury is worked; ferie are no suspension."""
    assert days_away(event) == days


@pytest.mark.parametrize(
    ("hours", "working", "held"),
    [
        (("8", "8"), "176", ("8", "8")),
        (("8", "8"), "16", ("86.5", "86.5")),
        (("80", "120"), "300", ("69.2", "103.8")),
        (("80", "93"), "176", ("80", "93")),
        (
            ("80", "96"),
            "176",
            ("78.63636363636363636363636364", "94.36363636363636363636363636"),
        ),
        (("0", "0"), "176", ()),
    ],
    ids=["days", "short-month", "over-the-month", "exact", "long-month", "no-hours"],
)
def test_the_hours_away_of_a_month(
    hours: tuple[str, str], working: str, held: tuple[str, ...]
) -> None:
    """173 hours for a month away, never more for a part of it."""
    away = dict(zip((_MON, _TUE), map(Decimal, hours), strict=True))

    result = hours_within(away, Decimal(working), _FULL)

    assert tuple(result.values()) == tuple(map(Decimal, held))
    assert tuple(result) == (_MON, _TUE)[: len(held)]


def test_the_profit_of_a_span() -> None:
    """Both ends are in; the days outside and those off are not."""
    profit = {_MON: Decimal(1), _TUE: Decimal(10), _WED: Decimal(100)}

    assert profit_between(profit, _MON, _TUE) == Decimal(11)
    assert profit_between(profit, _TUE, _WED) == Decimal(110)
    assert profit_between({}, _MON, _WED) == 0
    assert profit_between(profit, _MON, _WED, frozenset({_TUE})) == Decimal(101)


def test_a_span_without_profit_is_a_decimal_zero() -> None:
    """No day in the span: the zero is money, as the sum of the days is."""
    result = profit_between({}, _MON, _WED)

    assert isinstance(result, Decimal)
    assert result == Decimal(0)


def _ccnl(*, piecework: bool = True, apprentices: bool = False) -> CCNL:
    rules = SimpleNamespace(apprentices=apprentices) if piecework else None
    return cast(
        "CCNL",
        SimpleNamespace(
            meta=SimpleNamespace(ccnl_id="x-y"),
            work_rules=SimpleNamespace(piecework=rules),
        ),
    )


def _request(
    average: str | None,
    *events: WorkEvent,
    kind: RunKind = RunKind.REGULAR,
    contract: Permanent | Apprentice | None = None,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            piecework_hourly_average=None if average is None else Decimal(average),
            contract_type=contract or Permanent(),
            events=events,
            run=SimpleNamespace(run_kind=kind),
        ),
    )


def _average(day: date, average: str = "1.5") -> PieceworkEvent:
    return PieceworkEvent(day, Decimal(8), Decimal(0), "average", Decimal(average))


_SICK = SicknessEpisode("a", _MON, _TUE)
_SETTLING = PieceworkEvent(_MON, Decimal(8), Decimal(0), "settling", Decimal(9))


@pytest.mark.parametrize(
    "request_",
    [
        _request(None, _SICK, _average(_MON)),
        _request("0", _SICK, _average(_MON, "0")),
        _request("1.5", _SICK, _average(_WED)),
        _request("1.5", _SICK, _SETTLING, _average(_WED)),
        _request("1.5", _average(_MON, "2"), kind=RunKind.THIRTEENTH),
    ],
    ids=["unstated", "zero", "another-day", "settling", "thirteenth"],
)
def test_what_is_accepted(request_: PeriodCalculationRequest) -> None:
    """Hours elsewhere, other guarantees and the tredicesima."""
    check_piecework_average(_ccnl(), request_)


@pytest.mark.parametrize(
    ("request_", "field", "message"),
    [
        (
            _request("1.5", _SETTLING, _average(_WED, "2")),
            "PeriodFacts.piecework_hourly_average",
            (
                "the average of the quarter before is 1.5 in "
                "PeriodFacts.piecework_hourly_average and 2 in "
                "PieceworkEvent.average_profit"
            ),
        ),
        (
            _request("0", _average(_WED), kind=RunKind.TERMINATION),
            "PeriodFacts.piecework_hourly_average",
            (
                "the average of the quarter before is 0 in "
                "PeriodFacts.piecework_hourly_average and 1.5 in "
                "PieceworkEvent.average_profit"
            ),
        ),
        (
            _request("1.5", _SICK, _average(_WED), _average(_TUE)),
            "PieceworkEvent.guarantee",
            (
                "the hours at the average of 2026-03-03 fall in an absence that holds "
                "PeriodFacts.piecework_hourly_average: they would count twice"
            ),
        ),
    ],
    ids=["another-average", "zero-against-one", "twice"],
)
def test_what_is_refused(
    request_: PeriodCalculationRequest, field: str, message: str
) -> None:
    """Two averages of one quarter, and hours the absence already holds."""
    with pytest.raises(InvalidInputError) as raised:
        check_piecework_average(_ccnl(), request_)

    assert str(raised.value) == message
    assert raised.value.field == field
    assert raised.value.feature == "piecework"


def _apprentice() -> Apprentice:
    return object.__new__(Apprentice)


def test_a_worker_without_piecework_has_no_average() -> None:
    """A CCNL without the clause, or an apprentice it leaves out."""
    without = cast(
        "CCNL",
        SimpleNamespace(meta=SimpleNamespace(ccnl_id="x-y"), work_rules=None),
    )
    refused = [
        (without, _request("1.5")),
        (_ccnl(piecework=False), _request("1.5")),
        (_ccnl(), _request("1.5", contract=_apprentice())),
    ]
    for ccnl, request in refused:
        with pytest.raises(InvalidInputError) as raised:
            check_piecework_average(ccnl, request)
        assert str(raised.value) == "x-y has no piecework for the worker"
        assert raised.value.field == "PeriodFacts.piecework_hourly_average"
        assert raised.value.feature == "piecework"

    check_piecework_average(without, _request("0"))
    check_piecework_average(_ccnl(), _request("0", contract=_apprentice()))
    check_piecework_average(
        _ccnl(apprentices=True), _request("1.5", contract=_apprentice())
    )
