"""Complete extra-month decisions, missing-fact notices and payable rules."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.models import AccrualComparison
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.decision.services import (
    accrual_decisions,
    accrual_issue,
    accrual_rules,
)
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import run_schedule
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

PROVENANCE = RuleProvenance(status=ProvenanceStatus.MISSING)
START = date(2026, 6, 16)
UNKNOWN = frozenset(START + timedelta(days=n) for n in range(15))


def _ratei() -> tuple[ExtraMonthAccrual, ExtraMonthAccrual]:
    """Count June using caller rules: 13 workdays or 15 calendar days.

    Returns:
        The two June ratei, including the unknown absence days.
    """
    thirteenth = ExtraMonthAccrual.of(
        run_schedule(ExtraMonthKind.THIRTEENTH, 12, Decimal(1)),
        2026,
        EmploymentPeriod(START),
        rule=MonthAccrualRule(
            min_days=10,
            working_days=True,
            rule="june-working-days",
            provenance=PROVENANCE,
        ),
        unknown_days=UNKNOWN,
    )
    fourteenth = ExtraMonthAccrual.of(
        run_schedule(ExtraMonthKind.FOURTEENTH, 6, Decimal(1)),
        2026,
        EmploymentPeriod(START),
        rule=MonthAccrualRule(
            min_days=10,
            comparison=AccrualComparison.AT_LEAST,
            rule="june-calendar-days",
            provenance=PROVENANCE,
        ),
        unknown_days=UNKNOWN,
    )
    return thirteenth, fourteenth


def _context(*, history: bool = False) -> RunContext:
    """Pay two June windows without automatic termination settlements.

    Returns:
        The context of the two ratei and their opening balance.
    """
    ccnl = bundled_repository().load_ccnl("commercio-confcommercio")
    state = PeriodState(
        accrual=EmploymentAccrualState(
            extra_month_windows_known_from=date(2026, 7, 1) if history else None
        ),
        cash=PeriodState.zero().cash,
    )
    request = SimpleNamespace(
        extra_month_settlements=(),
        opening_state=state,
        weekly_hours=None,
        full_time_weekly_hours=None,
        erc_amount=None,
        employment_period=EmploymentPeriod(START),
    )
    thirteenth, fourteenth = _ratei()
    if history:
        thirteenth = replace(thirteenth, undetermined=False)
        fourteenth = replace(fourteenth, undetermined=False)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=request,
            contract=SimpleNamespace(
                ccnl=ccnl,
                tctx=SimpleNamespace(competence=SimpleNamespace(year=2026)),
            ),
            accrual=thirteenth,
            settlements=(fourteenth,),
        ),
    )


def test_june_ratei_decisions_record_all_fields() -> None:
    """Caller rules count June 16-30: 13 workdays and 15 calendar days.

    At ten days both qualify: June-December earns 7/12 of the thirteenth,
    while the July-June fourteenth earns 1/12. If those June days instead
    suspend accrual, each loses exactly one rateo (100 euro on 1200 euro).
    """
    ctx = _context()
    ccnl = ctx.contract.ccnl
    version = ccnl.ruleset.version if ccnl.ruleset is not None else "2026"
    expected = (
        CalculationDecision(
            capability="base_salary",
            status=CalculationStatus.PROVISIONAL,
            reason_code="required_fact_missing",
            rule="june-working-days",
            rule_version=version,
            inputs={
                "kind": "thirteenth",
                "window_start": "2026-06-16",
                "window_end": "2026-12-31",
                "months": "7",
                "day_units": Decimal(0),
                "partial_months": "1",
                "fraction": Decimal(7) / 12,
                "min_days": "10",
                "comparison": "at_least",
                "working_days": "true",
                "rule_origin": "engine_default",
                "scale": Decimal(1),
                "hours_ratio": "none",
                "state_through": "none",
                "state_matured": "none",
                "state_liquidated": "none",
                "state_weighted": "none",
                "state_days_known": "none",
            },
        ),
        CalculationDecision(
            capability="base_salary",
            status=CalculationStatus.PROVISIONAL,
            reason_code="required_fact_missing",
            rule="june-calendar-days",
            rule_version=version,
            inputs={
                "kind": "fourteenth",
                "window_start": "2026-06-16",
                "window_end": "2026-06-30",
                "months": "1",
                "day_units": Decimal(0),
                "partial_months": "1",
                "fraction": Decimal(1) / 12,
                "min_days": "10",
                "comparison": "at_least",
                "working_days": "false",
                "rule_origin": "engine_default",
                "scale": Decimal(1),
                "hours_ratio": "none",
                "state_through": "none",
                "state_matured": "none",
                "state_liquidated": "none",
                "state_weighted": "none",
                "state_days_known": "none",
            },
        ),
    )
    assert accrual_decisions(ctx) == expected


def test_unknown_june_absences_name_both_extra_months() -> None:
    """A 100 euro June rateo of each extra month needs the suspension fact."""
    assert accrual_issue(_context()) == CalculationIssue(
        code="accrual_suspension_unknown",
        capability="base_salary",
        message=(
            "the ratei of thirteenth, fourteenth depend on absences whose "
            "suspension of accrual is not stated: the amounts shown count "
            "them as accruing; state AbsenceEvent.suspends_accrual"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="suspends_accrual",
    )


def test_imported_history_names_both_unrecorded_june_windows() -> None:
    """An import known only since July omits both June ratei (100 euro each)."""
    assert accrual_issue(_context(history=True)) == CalculationIssue(
        code="extra_month_history_unknown",
        capability="base_salary",
        message=(
            "the ratei of thirteenth, fourteenth count as accruing the months "
            "before 2026-07-01, whose absences the state does not record "
            "(an earlier schema or an import without its windows): "
            "import the window with OpeningBalances.extra_month_windows"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="opening_state",
        blocks=False,
    )


def test_day_based_rule_has_no_minimum_days() -> None:
    """The caller's 365-day service rule earns 15/365 of June's rateo.

    Fifteen days of service from June 16-30 are 15/365 of a monthly
    salary, rather than a whole calendar month under a ten-day rule.
    """
    ctx = _context()
    mutable = cast("SimpleNamespace", ctx)
    mutable.accrual = ExtraMonthAccrual.of(
        run_schedule(ExtraMonthKind.THIRTEENTH, 12, Decimal(1)),
        2026,
        EmploymentPeriod(START, date(2026, 6, 30)),
        rule=MonthAccrualRule(
            min_days=None, comparison=AccrualComparison.SERVICE_DAYS_365
        ),
    )
    mutable.settlements = ()
    (decision,) = accrual_decisions(ctx)
    assert decision.inputs["min_days"] == "none"
    assert decision.inputs["day_units"] == Decimal(15) * 12 / 365
    assert decision.inputs["fraction"] == Decimal(15) / 365


def test_year_is_used_for_an_unversioned_contract() -> None:
    """June's 100 euro rateo belongs to the 2026 competence year."""
    ctx = _context()
    mutable = cast("SimpleNamespace", ctx.contract)
    mutable.ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    assert all(d.rule_version == "2026" for d in accrual_decisions(ctx))


def test_both_distinct_partial_month_rules_are_payable() -> None:
    """June adds 100 euro to each month; both ten-day rules decide that rateo."""
    assert accrual_rules(_context()) == (
        ("june-working-days", PROVENANCE),
        ("june-calendar-days", PROVENANCE),
    )
