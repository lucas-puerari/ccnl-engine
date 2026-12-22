"""The notice of an agreed diaria whose average is not stated."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.employment.fact.diaria.rules import DIARIA_FACT, diaria_issue
from ccnl_engine.events import LeaveTakenEvent, SicknessEpisode, WorkInjuryEvent
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("commercio-confcommercio")

_CCNL = load_ccnl("commercio-confcommercio")
_FERIE = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal("0.5"))
_ILLNESS = SicknessEpisode("E1", date(2026, 3, 2), date(2026, 3, 6))
_INJURY = WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31))


def _ctx(
    kind: RunKind = RunKind.REGULAR,
    *,
    level: str = "OV1",
    average: Decimal | None = None,
    closes: bool = False,
    events: tuple[object, ...] = (),
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=kind,
            closes_employment=closes,
            contract=SimpleNamespace(ccnl=_CCNL),
            request=SimpleNamespace(
                level_code=level, agreed_diaria_average=average, events=events
            ),
        ),
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(RunKind.THIRTEENTH),
        _ctx(RunKind.FOURTEENTH),
        _ctx(closes=True),
        _ctx(events=(_FERIE,)),
        _ctx(events=(object(), _ILLNESS)),
        _ctx(events=(_INJURY,)),
    ],
    ids=["tredicesima", "quattordicesima", "closing", "ferie", "illness", "injury"],
)
def test_a_run_that_pays_the_share_asks_the_average(ctx: RunContext) -> None:
    """A provisional notice that names the fact and blocks nothing."""
    issue = diaria_issue(ctx)

    assert issue is not None
    assert issue.code == "agreed_diaria_average_unknown"
    assert issue.capability == "base_salary"
    assert issue.fact == DIARIA_FACT == "agreed_diaria_average"
    assert issue.blocks is False
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.message == (
        "50% of a diaria fissa agreed with the worker is pay for the extra "
        "months, the ferie, the sickness and injury and the indemnities of the "
        "termination, and its monthly average is not stated: the run pays none; "
        "state PeriodFacts.agreed_diaria_average, zero for a worker without a "
        "diaria fissa"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(),
        _ctx(events=(object(),)),
        _ctx(RunKind.THIRTEENTH, level="4"),
        _ctx(RunKind.THIRTEENTH, average=Decimal(0)),
    ],
    ids=["regular", "other-event", "other-level", "stated"],
)
def test_no_notice_when_nothing_is_missing(ctx: RunContext) -> None:
    """A month that pays none, a level without the clause, a stated zero."""
    assert diaria_issue(ctx) is None
