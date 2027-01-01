"""The notice of an agreed diaria whose average is not stated."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.diaria.rules import (
    DIARIA_DAYS_FACT,
    DIARIA_FACT,
    diaria_issue,
)
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    PaternityLeaveEvent,
    PollingDutyEvent,
    SicknessEpisode,
    StudyPermitEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.leave.study.models import StudyPermitKind
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("commercio-confcommercio")

_CCNL = load_ccnl("commercio-confcommercio")
_FERIE = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal("0.5"))
_ILLNESS = SicknessEpisode("E1", date(2026, 3, 2), date(2026, 3, 6))
_INJURY = WorkInjuryEvent(date(2026, 1, 9), date(2026, 12, 31))
_DAY = date(2026, 3, 9)
_LEAVES = (
    MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30)),
    GenderViolenceLeaveEvent(days=(_DAY,)),
    LeaveTakenEvent(_DAY, LeaveBucket.ROL, Decimal(8)),
    StudyPermitEvent(_DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(8)),
    PollingDutyEvent((date(2026, 3, 22),), compensatory_rest=False),
)
_RECALL = MilitaryRecallEvent(date(2026, 3, 2), date(2026, 3, 6))


def _with_leave(leave: LeaveRules | None) -> CCNL:
    work = _CCNL.work_rules
    assert work is not None
    changed = work.model_copy(update={"leave_rules": leave})
    return _CCNL.model_copy(update={"work_rules": changed})


def _without_deadline() -> CCNL:
    work = _CCNL.work_rules
    assert work is not None
    assert work.leave_rules is not None
    return _with_leave(work.leave_rules.model_copy(update={"permit_deadline": None}))


_NO_LEAVE, _NO_DEADLINE = _with_leave(None), _without_deadline()


def _ctx(
    kind: RunKind = RunKind.REGULAR,
    *,
    level: str = "OV1",
    average: Decimal | None = None,
    days: Decimal | None = None,
    closes: bool = False,
    events: tuple[object, ...] = (),
    month: int = 3,
    carryover: bool | None = None,
    ccnl: CCNL = _CCNL,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=kind,
            closes_employment=closes,
            contract=SimpleNamespace(ccnl=ccnl),
            request=SimpleNamespace(
                level_code=level,
                held_roles=frozenset(),
                agreed_diaria_average=average,
                agreed_diaria_days=days,
                events=events,
                period_id=PeriodId(2026, month),
                employer=EmployerProfile(
                    headcount=Headcount(20), permit_carryover=carryover
                ),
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
        *(_ctx(events=(event,)) for event in _LEAVES),
        _ctx(events=(PaternityLeaveEvent((_DAY,)),)),
        _ctx(month=12, carryover=False),
        _ctx(month=6, carryover=True),
    ],
    ids=[
        "tredicesima",
        "quattordicesima",
        "closing",
        "ferie",
        "illness",
        "injury",
        "maternity",
        "violence",
        "permit",
        "study",
        "polls",
        "paternity",
        "december",
        "june",
    ],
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
        "months, the ferie, the paid permits, the sickness, injury, maternity "
        "and gender-violence leave (in the last at the employer's charge, as "
        "the law does not say that INPS refunds it), for the TFR of these and of "
        "the compulsory paternity leave, and the indemnities of the "
        "termination, and its monthly average is not stated: the run pays none; "
        "state PeriodFacts.agreed_diaria_average, zero for a worker without a "
        "diaria fissa"
    )


def test_a_month_with_an_average_asks_the_days_without_the_diaria() -> None:
    """The weekday holidays and union permits have no event: a notice."""
    issue = diaria_issue(_ctx(average=Decimal(1000), events=(_FERIE,)))

    assert issue is not None
    assert issue.code == "agreed_diaria_days_unknown"
    assert issue.capability == "base_salary"
    assert issue.fact == DIARIA_DAYS_FACT == "agreed_diaria_days"
    assert issue.blocks is False
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.message == (
        "the part of the diaria fissa that is pay is due also for the paid days "
        "without the diaria that no event states (the weekday holidays not spent "
        "travelling, the union permits), which are not stated: the run pays none; "
        "state PeriodFacts.agreed_diaria_days, zero for none"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(),
        _ctx(events=(object(),)),
        _ctx(RunKind.THIRTEENTH, level="4"),
        _ctx(RunKind.THIRTEENTH, average=Decimal(0)),
        _ctx(average=Decimal(0)),
        _ctx(average=Decimal(1000), days=Decimal(0)),
        _ctx(RunKind.THIRTEENTH, average=Decimal(1000)),
        _ctx(level="4", average=Decimal(1000)),
        _ctx(events=(_RECALL,)),
        _ctx(month=12),
        _ctx(month=6, carryover=False),
        _ctx(RunKind.TERMINATION, month=12, carryover=False),
        _ctx(month=12, carryover=False, ccnl=_NO_LEAVE),
        _ctx(month=12, carryover=False, ccnl=_NO_DEADLINE),
    ],
    ids=[
        "regular",
        "other-event",
        "other-level",
        "stated",
        "no-diaria",
        "days-stated",
        "extra-month",
        "other-level-average",
        "recall",
        "carryover-unknown",
        "june-not-carried",
        "not-regular",
        "no-leave-rules",
        "no-deadline",
    ],
)
def test_no_notice_when_nothing_is_missing(ctx: RunContext) -> None:
    """A month that pays none, a level without the clause, a stated zero."""
    assert diaria_issue(ctx) is None
