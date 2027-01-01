"""The sum paid at the end of a worker's short employment (Prevedi, point 3).

An employment of up to three months of a worker hired from 1 October 2025
ends with a gross sum: table A times the months for an impiegato (level 3,
10.40 a month: 31.20 for three months), table B times the ordinary hours for
an operaio (level 2, 0.060876 an hour, rounded to the euro and paid net to the
Cassa Edile: 480 hours give 29.22, 29).  An apprentice gets no sum and a notice.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.fund.contractual.end_sum.services import CODE, EndSum
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.period.results import PeriodResult

_IMPIEGATI, _OPERAI = "edilizia-ance-impiegati", "edilizia-ance"
_HIRED = date(2026, 10, 1)
_ZERO = Decimal(0)


def _run(
    run: PayrollRun,
    hired: date,
    ended: date | None = None,
    *,
    slug: str = _IMPIEGATI,
    level: str = "3",
    hours: str | None = None,
    earlier: tuple[str, ...] | None = None,
    apprentice: bool = False,
) -> PeriodResult:
    """Calculate a full-time worker of ``slug`` hired on ``hired`` for ``run``.

    Returns:
        The result of the period, with the facts given.
    """
    operaio = slug == _OPERAI
    full = WeeklyHours(Decimal(40))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 20),
            employment=Employment(
                ccnl_id=slug,
                level_code=level,
                category=WorkerCategory.OPERAIO
                if operaio
                else WorkerCategory.IMPIEGATO,
                contract_type=Apprentice(months_elapsed=1, track="standard")
                if apprentice
                else Permanent(),
                employment_period=EmploymentPeriod(hired, ended),
                weekly_hours=full,
                full_time_weekly_hours=full,
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                paid_into_fund_before=False,
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=None
                if hours is None
                else ContributableHours(Decimal(hours)),
                earlier_ordinary_hours=None
                if earlier is None
                else tuple(Decimal(h) for h in earlier),
            ),
            opening_state=fresh_tax_year(),
        )
    )


def _sum(result: PeriodResult) -> Decimal | None:
    """Return the amount of the sum paid at the end.

    Returns:
        The amount, or None when no sum is paid.
    """
    return next(
        (
            i.amount
            for i in result.pay_items
            if getattr(i, "allowance_code", None) == CODE
        ),
        None,
    )


def _codes(result: PeriodResult) -> set[str]:
    """Return the codes of the issues of the result.

    Returns:
        The set of issue codes.
    """
    return {i.code for i in result.issues}


def test_an_impiegato_gets_table_a_for_each_month_of_a_three_month_job() -> None:
    """Hired 1 October 2026, ended 31 December: 10.40 x 3 = 31.20 at the end."""
    result = _run(PayrollRun.regular(2026, 12), _HIRED, date(2026, 12, 31))
    assert _sum(result) == Decimal("31.20")


def test_a_job_of_more_than_three_months_gets_no_sum() -> None:
    """Hired 1 September 2026, ended 31 December: four months, no sum."""
    result = _run(PayrollRun.regular(2026, 12), date(2026, 9, 1), date(2026, 12, 31))
    assert _sum(result) is None


def test_an_operaio_gets_table_b_for_the_hours_of_three_months() -> None:
    """160 hours in each of three months: 0.060876 x 480 = 29.22, paid as 29."""
    result = _run(
        PayrollRun.regular(2026, 12),
        _HIRED,
        date(2026, 12, 31),
        slug=_OPERAI,
        level="2",
        hours="160",
        earlier=("160", "160"),
    )
    assert _sum(result) == Decimal(29)


def test_an_operaio_without_the_hours_of_the_month_gets_a_blocker() -> None:
    """Hours of the month not stated: no sum and the end hours issue."""
    result = _run(
        PayrollRun.regular(2026, 12),
        _HIRED,
        date(2026, 12, 31),
        slug=_OPERAI,
        level="2",
        earlier=("160", "160"),
    )
    assert _sum(result) is None
    assert "contractual_fund_end_hours_unknown" in _codes(result)


def test_a_job_within_one_month_has_no_earlier_hours() -> None:
    """Hired and ended in October, 80 hours: 0.060876 x 80 = 4.87, paid as 5."""
    result = _run(
        PayrollRun.regular(2026, 10),
        _HIRED,
        date(2026, 10, 10),
        slug=_OPERAI,
        level="2",
        hours="80",
    )
    assert _sum(result) == Decimal(5)
    assert "contractual_fund_earlier_hours_unknown" not in _codes(result)


def test_an_apprentice_gets_no_sum_and_a_notice() -> None:
    """The tables print no value for an apprentice: no sum, the notice instead."""
    result = _run(
        PayrollRun.regular(2026, 12),
        _HIRED,
        date(2026, 12, 31),
        apprentice=True,
    )
    assert _sum(result) is None
    assert "contractual_fund_end_sum_not_computed" in _codes(result)


def test_the_end_sum_joins_the_inps_and_irpef_bases_only() -> None:
    """31.20 more in the INPS and IRPEF bases; the TFR base and the lists stay."""
    old_decision = cast("CalculationDecision", SimpleNamespace(name="old"))
    new_decision = cast("CalculationDecision", SimpleNamespace(name="new"))
    old_issue = cast("CalculationIssue", SimpleNamespace(name="old"))
    new_issue = cast("CalculationIssue", SimpleNamespace(name="new"))
    totals = _EventTotals(
        inps_base=Decimal(1000),
        tfr_base=Decimal(1000),
        irpef_base=Decimal(1000),
        fringe_value=_ZERO,
        fringe_inps=_ZERO,
        fringe_irpef=_ZERO,
        substitute_base=_ZERO,
        decisions=(old_decision,),
        issues=(old_issue,),
    )
    total = EndSum(
        amount=Decimal("31.20"),
        decisions=(new_decision,),
        issues=(new_issue,),
    ).added_to(totals)
    assert total.inps_base == Decimal("1031.20")
    assert total.irpef_base == Decimal("1031.20")
    assert total.tfr_base == Decimal(1000)
    assert total.decisions == (old_decision, new_decision)
    assert total.issues == (old_issue, new_issue)


@pytest.mark.parametrize(("hours", "paid"), [("8", None), ("9", Decimal(1))])
def test_a_sum_that_rounds_to_no_euro_is_not_paid(
    hours: str, paid: Decimal | None
) -> None:
    """0.060876 x 8 = 0.49, rounded to nothing; x 9 = 0.55, paid as 1."""
    result = _run(
        PayrollRun.regular(2026, 10),
        _HIRED,
        date(2026, 10, 2),
        slug=_OPERAI,
        level="2",
        hours=hours,
    )

    assert _sum(result) == paid
