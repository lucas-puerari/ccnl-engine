"""The notice of a pieceworker away whose average is not stated."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.piecework.rules import piecework_issue
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    PieceworkEvent,
    SicknessEpisode,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.tfr.models import SupplementTfr

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 3, 2)
_SICK = SicknessEpisode("a", _DAY, _DAY)
_FERIE = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(1))
_WORK = PieceworkEvent(_DAY, Decimal(8), Decimal(9))
_PIECEWORK = SimpleNamespace(premium_role="cottimista")


def _ctx(
    *events: WorkEvent,
    roles: frozenset[str] | None = None,
    average: str | None = None,
    rules: SimpleNamespace | None = _PIECEWORK,
    tfr: SupplementTfr | None = None,
) -> RunContext:
    work = SimpleNamespace(
        piecework=rules, supplement_tfr=SimpleNamespace(piecework=tfr)
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=SimpleNamespace(work_rules=work)),
            request=SimpleNamespace(
                events=events,
                roles=roles,
                piecework_hourly_average=None if average is None else Decimal(average),
            ),
        ),
    )


_ROLE = frozenset({"cottimista"})


@pytest.mark.parametrize(
    "ctx",
    [_ctx(_SICK, roles=_ROLE), _ctx(_SICK, _WORK), _ctx(_WORK, _SICK, _FERIE)],
    ids=["role", "work", "among-others"],
)
def test_the_notice(ctx: RunContext) -> None:
    """It names the fact and does not block."""
    issue = piecework_issue(ctx)

    assert issue is not None
    assert issue.code == "piecework_hourly_average_unknown"
    assert issue.capability == "piecework"
    assert issue.fact == "piecework_hourly_average"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.message == (
        "the worker is paid by piecework and the pay of the sickness, injury and "
        "maternity and the TFR of these and of the other protected leaves hold the "
        "average profit, which is not stated: the run pays none; state "
        "PeriodFacts.piecework_hourly_average, the hourly average of the quarter "
        "before unless the CCNL names another time, zero for none"
    )


def test_the_notice_of_a_ccnl_with_none_in_the_tfr() -> None:
    """The pay alone holds the profit."""
    issue = piecework_issue(_ctx(_SICK, _WORK, tfr=SupplementTfr.EXCLUDED))

    assert issue is not None
    assert (
        "the pay of the sickness, injury and maternity holds the average profit, "
        "which is not stated"
    ) in issue.message


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(_SICK),
        _ctx(_SICK, roles=frozenset({"other"})),
        _ctx(_WORK, _FERIE, roles=_ROLE),
        _ctx(_SICK, _WORK, average="0"),
        _ctx(_SICK, _WORK, average="1"),
        _ctx(_SICK, _WORK, rules=None),
    ],
    ids=["no-sign", "another-role", "at-work", "zero", "stated", "no-clause"],
)
def test_no_notice(ctx: RunContext) -> None:
    """Without piecework, at work, or with the average stated."""
    assert piecework_issue(ctx) is None


def test_a_ccnl_without_work_rules_has_none() -> None:
    """Nothing to read."""
    ctx = _ctx(_SICK, _WORK)
    ctx.contract.ccnl.work_rules = None  # type: ignore[misc]

    assert piecework_issue(ctx) is None
