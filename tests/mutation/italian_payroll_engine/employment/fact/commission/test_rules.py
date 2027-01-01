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
    _tfr_issue,
    commission_issues,
)
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent
from italian_payroll_engine.inputs import CommissionFacts, EmploymentPeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commercio_commission_averages_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PayrollRun, PeriodResult
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("commercio-confcommercio")

_FIXED = {"fixed_part": "1257.46"}
_CCNL = load_ccnl("commercio-confcommercio")
_NIGHT = date(2026, 3, 10)
_PRICED = (
    NightShiftEvent(_NIGHT, Decimal(20)),
    OvertimeEvent(_NIGHT, Decimal(2), hourly_rate=Decimal(12)),
)


def _asked(result: PeriodResult) -> list[tuple[str | None, str | None]]:
    return [
        (i.fact, i.capability)
        for i in result.issues
        if i.code.startswith("commission_")
    ]


@pytest.mark.parametrize(
    ("run", "events", "fact", "capability"),
    [
        (text._DECEMBER, (), "year_average", "base_salary"),
        (text._JUNE, (), "twelve_month_average", "base_salary"),
        (text._MARCH, (text._FERIE,), "leave_amount", "leave"),
        (text._MARCH, (text._PERMIT,), "twelve_month_average", "base_salary"),
        (text._MARCH, (text._ILLNESS,), "twelve_month_average", "base_salary"),
        (text._MARCH, (text._OVERTIME,), "half_year_average", "overtime"),
        (text._MARCH, (text._NIGHT,), "half_year_average", "overtime"),
        (text._NOVEMBER, (), "twelve_month_average", "base_salary"),
    ],
)
def test_the_institute_of_a_run_asks_its_average(
    run: PayrollRun, events: tuple[WorkEvent, ...], fact: str, capability: str
) -> None:
    """One blocker, naming the fact and the capability of the institute."""
    result = text._run(run, *events, stated=_FIXED)
    assert _asked(result) == [(fact, capability)]


def test_the_message_names_the_institutes_and_the_field() -> None:
    """An operatore di vendita reads one field: one blocker for the three."""
    result = text._run(text._MARCH, text._FERIE, level="OV1", period=text._ENDED)
    (issue,) = (i for i in result.issues if i.code.startswith("commission_"))
    assert issue.code == "commission_twelve_month_average_unknown"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert issue.message == (
        "the worker is paid by commission and the tredicesima, quattordicesima, "
        "ferie, paid absences, holidays on a Sunday and residual leave hold their "
        "average, which is not stated: the run pays the fixed part only; state "
        "CommissionFacts.twelve_month_average, zero for none"
    )


def test_tfr_missing_average_issue_identifies_the_blocker() -> None:
    """The missing suspension average blocks the TFR capability."""
    issue = _tfr_issue()
    assert issue.code == "commission_twelve_month_average_unknown"
    assert issue.capability == "tfr"
    assert issue.fact == "twelve_month_average"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks


def test_tfr_missing_average_issue_explains_the_fixed_base() -> None:
    """The caller can see the omission and how to state no average."""
    assert _tfr_issue().message == (
        "the worker is paid by commission and the TFR of the sickness, injury "
        "or leave holds their average, which is not stated: the TFR base holds "
        "the fixed part only; state CommissionFacts.twelve_month_average, zero "
        "for none"
    )


def test_the_end_of_level_4_asks_each_window() -> None:
    """The ratei of the two extra months, the notice and the residual leave."""
    result = text._run(text._MARCH, text._NOTICE, period=text._ENDED, stated=_FIXED)
    assert _asked(result) == [
        ("year_average", "base_salary"),
        ("twelve_month_average", "base_salary"),
        ("notice_average", "termination_notice"),
    ]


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


def test_nothing_is_asked_without_an_institute_or_a_need() -> None:
    """A plain month, hours the caller prices, no sign of commissions."""
    assert _asked(text._run(text._MARCH, stated=_FIXED)) == []
    priced = text._run(text._MARCH, *_PRICED, stated=_FIXED)
    assert _asked(priced) == []
    assert _asked(text._run(text._DECEMBER)) == []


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
