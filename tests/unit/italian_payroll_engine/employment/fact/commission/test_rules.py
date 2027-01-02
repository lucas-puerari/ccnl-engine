"""The blocker of an average commission a run needs and does not know."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.commission.rules import (
    _notice_average,
    _of_event,
    _tfr_issue,
    _windows,
    commission_issues,
)
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import CommissionFacts, EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.variable_pay.commission.window.rules import Window
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commercio_commission_averages_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("commercio-confcommercio")
_CCNL = load_ccnl("commercio-confcommercio")
_NIGHT = date(2026, 3, 10)


def test_tfr_missing_average_issue_identifies_the_blocker() -> None:
    """The missing suspension average blocks the TFR and says how to state none."""
    issue = _tfr_issue()
    assert issue.code == "commission_twelve_month_average_unknown"
    assert issue.capability == "tfr"
    assert issue.fact == "twelve_month_average"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert issue.message == (
        "the worker is paid by commission and the TFR of the sickness, injury "
        "or leave holds their average, which is not stated: the TFR base holds "
        "the fixed part only; state CommissionFacts.twelve_month_average, zero "
        "for none"
    )


def test_the_permits_past_their_deadline_ask_the_average() -> None:
    """December pays them when the employer sets no later deadline."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            run_kind=text._MARCH.run_kind,
            settlements=(),
            closes_employment=False,
            contract=SimpleNamespace(ccnl=_CCNL),
            request=SimpleNamespace(
                level_code="4",
                events=(),
                commission=CommissionFacts(),
                roles=None,
                period_id=PeriodId(2026, 12),
                employer=EmployerProfile(
                    headcount=Headcount(20), permit_carryover=False
                ),
            ),
        ),
    )
    assert [i.fact for i in commission_issues(ctx)] == ["twelve_month_average"]


def test_a_rateo_already_paid_asks_nothing() -> None:
    """A window with nothing accrued reads no average."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            run_kind=text._MARCH.run_kind,
            settlements=(
                SimpleNamespace(kind=text._DECEMBER.run_kind, accrued=0),
                SimpleNamespace(kind=text._JUNE.run_kind, accrued=1),
            ),
            closes_employment=True,
            contract=SimpleNamespace(ccnl=_CCNL),
            request=SimpleNamespace(
                level_code="4", events=(), commission=CommissionFacts(), roles=None
            ),
        ),
    )
    assert [i.fact for i in commission_issues(ctx)] == ["twelve_month_average"]
    assert tuple(_windows(ctx)) == (Window.FOURTEENTH, Window.OTHER)


def test_the_extra_month_run_reads_its_window_without_a_settlement() -> None:
    """The active tredicesima run itself needs the yearly average."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 12),
        payment_date=date(2026, 12, 18),
        run=text._DECEMBER,
        ccnl_id="commercio-confcommercio",
        level_code="4",
        commission=CommissionFacts(),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert [issue.fact for issue in commission_issues(ctx)] == ["year_average"]


def test_a_sickness_that_only_the_tfr_reads_asks_the_average() -> None:
    """A viaggiatore of Alimentaristi cooperative gets it in the 13th only."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="alimentaristi-cooperative-e016",
        level_code="2",
        roles=frozenset({"viaggiatore_piazzista"}),
        events=(SicknessEpisode("s1", _NIGHT, _NIGHT),),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    (issue,) = commission_issues(ctx)

    assert (issue.capability, issue.fact) == ("tfr", "twelve_month_average")


@pytest.mark.parametrize(
    ("event", "window"),
    [
        (LeaveTakenEvent(_NIGHT, LeaveBucket.FERIE, Decimal(1)), Window.LEAVE),
        (LeaveTakenEvent(_NIGHT, LeaveBucket.ROL, Decimal(1)), Window.OTHER),
        (NoticeIndemnityEvent(_NIGHT), Window.NOTICE),
        (OvertimeEvent(_NIGHT, Decimal(1)), Window.OVERTIME),
        (OvertimeEvent(_NIGHT, Decimal(1), hourly_rate=Decimal(12)), None),
        (NightShiftEvent(_NIGHT, hours=Decimal(1)), Window.OVERTIME),
        (NightShiftEvent(_NIGHT, supplement_amount=Decimal(12)), None),
    ],
)
def test_only_the_unpriced_institute_selects_its_commission_window(
    event: object, window: Window | None
) -> None:
    """Ferie, residual leave, notice and unpriced premiums use distinct windows."""
    assert _of_event(event) is window


@pytest.mark.parametrize("average", [None, Decimal(0)], ids=["missing", "zero"])
def test_overtime_only_blocks_when_its_average_is_unstated(
    average: Decimal | None,
) -> None:
    """Unpriced overtime needs the half-year average; an explicit zero suffices."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        events=(OvertimeEvent(_NIGHT, Decimal(1)),),
        commission=CommissionFacts(half_year_average=average),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    issues = commission_issues(ctx)

    if average is None:
        (issue,) = issues
        assert issue.fact == "half_year_average"
        assert issue.capability == "overtime"
        assert issue.status is CalculationStatus.INCOMPLETE
    else:
        assert issues == ()


def test_termination_also_checks_leave_for_an_ordinary_worker() -> None:
    """Termination reads leave but requires no fact of a non-commissioned worker."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 31),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employment_period=EmploymentPeriod(date(2026, 3, 1), date(2026, 3, 31)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert tuple(_windows(ctx))[-2:] == (Window.LEAVE, Window.OTHER)
    assert commission_issues(ctx) == ()


def _dismissed(facts: CommissionFacts | None) -> RunContext:
    """Return a private hospital run with a notice indemnity and nothing else.

    Returns:
        The context the windows are read from.
    """
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=text._MARCH.run_kind,
            settlements=(),
            closes_employment=True,
            contract=SimpleNamespace(ccnl=load_ccnl("sanita-privata-aiop-aris")),
            request=SimpleNamespace(
                level_code="C",
                events=(NoticeIndemnityEvent(_NIGHT),),
                commission=facts,
                roles=None,
            ),
        ),
    )


@pytest.mark.census("sanita-privata-aiop-aris")
def test_the_average_of_the_notice_is_asked_without_blocking() -> None:
    """Art. 72: one notice, none once an amount or zero is stated."""
    (issue,) = commission_issues(_dismissed(None))
    assert issue.code == "notice_variable_average_unstated"
    assert issue.capability == "termination_notice"
    assert issue.fact == "notice_average"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.message == (
        "the indemnity in place of the notice holds no average of the yearly award "
        "and of the continuous daily allowances (a yearly award of 450.00 is 37.50 "
        "a month): state their monthly average of the last three years, or of the "
        "shorter service, in CommissionFacts.notice_average, zero for none"
    )
    for amount in ("0", "37.50"):
        stated = CommissionFacts(notice_average=Decimal(amount))
        assert commission_issues(_dismissed(stated)) == ()


def test_the_notice_names_no_amount_without_an_award() -> None:
    """Commercio has no yearly award of attendance."""
    assert "allowances: state their" in _notice_average(_CCNL).message
