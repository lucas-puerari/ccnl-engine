"""Payroll debt chains in payment order without changing a debt-free payslip."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.obligation.models import EmploymentObligations
from italian_payroll_engine.balance.serializers import (
    period_state_from_json,
    period_state_to_json,
)
from italian_payroll_engine.events import FringeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    OpeningBalances,
    PeriodState,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    request_from_json,
    request_to_json,
)
from italian_payroll_engine.ledger.models import AccountKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_D = Decimal
_START = date(2026, 1, 1)
_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="7",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(_START, None),
    seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
    weekly_hours=WeeklyHours(_D(20)),
    full_time_weekly_hours=WeeklyHours(_D(40)),
)
_EMPLOYER = EmployerProfile(
    headcount=Headcount(20), contractual_funds=frozenset({"ebt", "fondo_est"})
)
_FACTS = PeriodFacts(regione="IT-25", comune_belfiore="F205")


def _plan(fringe: int, end: date | None = None) -> CompetenceYearPlan:
    """Plan the year of a part-time worker with a benefit in kind.

    Returns:
        The plan with a March benefit and optional employment end.
    """
    return CompetenceYearPlan(
        year=2026,
        employment=replace(
            _EMPLOYMENT, employment_period=EmploymentPeriod(_START, end)
        ),
        employer=_EMPLOYER,
        default_facts=_FACTS,
        periods={
            3: replace(_FACTS, events=(FringeEvent(date(2026, 3, 10), _D(fringe)),))
        },
    )


def _debt_lines(result: PeriodResult) -> list[tuple[AccountKind, Decimal]]:
    """Pick out net debt entries.

    Returns:
        The account and amount of each net debt entry.
    """
    return [
        (entry.account, entry.amount)
        for entry in result.ledger_entries
        if entry.account
        in {AccountKind.NET_PAY_SHORTFALL, AccountKind.NET_PAY_DEBT_RECOVERY}
    ]


def test_year_recovers_only_the_net_left_after_other_deductions() -> None:
    """Until November the tax shortfall uses all available pay first."""
    periods = (
        PayrollEngine.bundled().calculate_competence_year(_plan(14000)).period_results
    )
    march, november, thirteenth, december = periods[2], *periods[-3:]
    assert (march.period_net, march.net_pay_debt) == (_D(0), _D("838.57"))
    assert _debt_lines(march) == [(AccountKind.NET_PAY_SHORTFALL, _D("838.57"))]
    (shortfall,) = (
        line
        for line in march.payslip_lines()
        if line.engine_code == "net_pay_shortfall"
    )
    assert shortfall.earning == _D("838.57")
    (notice,) = (i for i in march.issues if i.code == "net_pay_debt_carried")
    assert not notice.blocks
    assert "838.57" in notice.message
    assert "recover from later payslips" in notice.message
    assert "INPS contributions are remitted in full" in notice.message
    assert all(
        r.net_pay_debt == march.net_pay_debt and not _debt_lines(r)
        for r in periods[3:-3]
    )
    assert (november.period_net, november.net_pay_debt) == (_D(0), _D("408.36"))
    assert _debt_lines(november) == [(AccountKind.NET_PAY_DEBT_RECOVERY, _D("430.21"))]
    assert (thirteenth.period_net, thirteenth.net_pay_debt) == (_D("161.84"), _D(0))
    assert _debt_lines(thirteenth) == [
        (AccountKind.NET_PAY_DEBT_RECOVERY, _D("408.36"))
    ]
    assert december.net_pay_debt == 0
    assert _debt_lines(december) == []
    assert all(r.period_net >= 0 for r in periods)
    assert not any(
        i.code.startswith("net_pay_debt_")
        for r in (november, thirteenth)
        for i in r.issues
    )


def test_employment_end_reports_debt_for_settlement_outside_payroll() -> None:
    """The residual is in the final result but not in the next opening state."""
    year = PayrollEngine.bundled().calculate_competence_year(
        _plan(20000, date(2026, 4, 30))
    )
    march, april = year.period_results[-2:]
    assert (march.period_net, march.net_pay_debt) == (_D(0), _D("1483.97"))
    assert (april.period_net, april.net_pay_debt) == (_D(0), _D("1483.97"))
    assert _debt_lines(april) == []
    assert april.closing_state.cash.obligations.net_pay_debt == 0
    (issue,) = (i for i in april.issues if i.code == "net_pay_debt_residual")
    assert "1483.97" in issue.message


def test_adjustment_paid_after_employment_end_reports_residual_debt() -> None:
    """An adjustment paid after termination has no later payslip for recovery."""
    engine = PayrollEngine.bundled()
    plan = _plan(0, date(2026, 3, 31))
    final = engine.calculate_competence_year(plan).period_results[-1]
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.adjustment(2026, 3),
            payment_date=date(2026, 4, 15),
            employment=plan.employment,
            employer=_EMPLOYER,
            facts=replace(_FACTS, events=(FringeEvent(date(2026, 3, 15), _D(20000)),)),
            opening_state=final.closing_state,
        )
    )
    assert (result.period_net, result.net_pay_debt) == (_D(0), _D("1951.33"))
    assert _debt_lines(result) == [(AccountKind.NET_PAY_SHORTFALL, _D("1951.33"))]
    assert result.closing_state.cash.obligations.net_pay_debt == 0
    (issue,) = (i for i in result.issues if i.code.startswith("net_pay_debt_"))
    assert issue.code == "net_pay_debt_residual"
    assert "1951.33" in issue.message


def test_opening_amount_and_serialized_state_recover_without_duplication() -> None:
    """External debt is net-only; chaining takes just the remaining balance."""
    engine = PayrollEngine.bundled()
    january = PeriodInput(
        run=PayrollRun.regular(2026, 1),
        payment_date=date(2026, 1, 27),
        employment=_EMPLOYMENT,
        employer=_EMPLOYER,
        facts=_FACTS,
    )
    control = engine.calculate_period(january)
    assert control.period_net == _D("751.73")
    assert control.net_pay_debt == 0
    assert _debt_lines(control) == []
    imported = engine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(),
            recoveries=(),
            surtax_obligations=(),
            net_pay_debt=_D("800.00"),
        )
    )
    request = replace(january, opening_state=imported)
    replayed = request_from_json(request_to_json(request), PeriodInput)
    assert replayed == request
    result = engine.calculate_period(replayed)
    assert result.period_net == 0
    assert result.net_pay_debt == _D("48.27")
    assert _debt_lines(result) == [(AccountKind.NET_PAY_DEBT_RECOVERY, _D("751.73"))]
    assert result.period_employer_cost == control.period_employer_cost
    assert result.closing_state.cash.tax == control.closing_state.cash.tax
    assert result.remittance_summary() == control.remittance_summary()
    text = period_state_to_json(result.closing_state, envelope={})
    opening = period_state_from_json(text).state
    assert opening == result.closing_state
    following = engine.calculate_period(
        replace(
            january,
            run=PayrollRun.regular(2026, 2),
            payment_date=date(2026, 2, 27),
            opening_state=opening,
        )
    )
    assert following.period_net == _D("703.46")
    assert following.net_pay_debt == 0
    assert _debt_lines(following) == [(AccountKind.NET_PAY_DEBT_RECOVERY, _D("48.27"))]
    year = engine.calculate_competence_year(replace(_plan(0), opening_state=imported))
    assert _debt_lines(year.period_results[0]) == _debt_lines(result)
    assert _debt_lines(year.period_results[1]) == _debt_lines(following)


@pytest.mark.parametrize("debt", [None, _D("100.00")])
def test_opening_debt_does_not_establish_missing_history(debt: Decimal | None) -> None:
    """A debt carried in a zero state cannot establish prior history."""
    engine = PayrollEngine.bundled()
    started = date(2024, 1, 1)
    employment = replace(
        _EMPLOYMENT,
        employment_period=EmploymentPeriod(started, None),
        seniority=SeniorityFact.since(started, SenioritySource.EMPLOYER_RECORDS),
    )
    january = PeriodInput(
        run=PayrollRun.regular(2026, 1),
        payment_date=date(2026, 1, 27),
        employment=employment,
        employer=_EMPLOYER,
        facts=_FACTS,
    )
    if debt is not None:
        opening = PeriodState(
            cash=TaxCashState(obligations=EmploymentObligations(net_pay_debt=debt))
        )
        january = replace(january, opening_state=opening)
    result = engine.calculate_period(january)
    assert any(issue.code == "opening_state_unknown" for issue in result.issues)
    assert not result.closing_state.history_known
    assert result.period_net == _D("740.53") - (debt or _D(0))
