"""Base-stage decisions of a domestic employer outside tax withholding."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import ContributableHours, WeeklyHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.decision.services import base_stage_decisions
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import run_amounts
from italian_payroll_engine.run.types import PeriodId


def test_non_agent_reports_contributions_and_tfr_but_no_irpef_stage() -> None:
    """DPR 600/1973 art. 23: households contribute but do not withhold IRPEF."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="lavoro-domestico-convivente",
            level_code="A",
            employer=EmployerProfile(headcount=Headcount(1)),
            weekly_hours=WeeklyHours(Decimal(40)),
            contributable_hours=ContributableHours(Decimal(100)),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    totals = variable_events(ctx)[0]
    decisions = base_stage_decisions(ctx, totals, run_amounts(ctx, totals))
    assert tuple(decision.capability for decision in decisions) == (
        "base_salary",
        "inps_employee",
        "inps_employer",
        "tfr",
    )
    # INPS 2026 domestic band for over 24 weekly hours: EUR 0.31 per paid hour.
    assert decisions[1].amount == Decimal("0.31") * 100
