"""The two INPS decisions explain the entire contribution posting."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import Employment
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.minimum_base.notice.services import ISSUE_CODE
from italian_payroll_engine.decision.models import CalculationStatus, DecisionOrigin
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.support import DOMESTIC, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult

D = Decimal


def _decisions(result: PeriodResult) -> tuple[CalculationDecision, CalculationDecision]:
    """Return the employee and employer decisions in their statutory order.

    Returns:
        The worker and employer decisions.
    """
    return tuple(
        next(d for d in result.decisions if d.capability == side)
        for side in ("inps_employee", "inps_employer")
    )  # type: ignore[return-value]


def _check(
    result: PeriodResult,
    *,
    reason: str,
    rule: str,
    document: str,
    status: tuple[CalculationStatus, CalculationStatus],
    inputs: tuple[dict[str, Decimal | str], dict[str, Decimal | str]],
    amounts: tuple[Decimal | None, Decimal | None],
) -> None:
    """Check every public decision field, including both sides' provenance."""
    for side, decision, state, data, amount in zip(
        ("inps_employee", "inps_employer"),
        _decisions(result),
        status,
        inputs,
        amounts,
        strict=True,
    ):
        assert decision.capability == side
        assert decision.status is state
        assert decision.reason_code == reason
        assert decision.rule == rule
        assert decision.rule_version == "2026.1"
        assert dict(decision.inputs) == data
        assert decision.source is not None
        assert decision.source.source_document.document_id == document
        assert decision.amount == amount
        assert decision.origin is DecisionOrigin.ENGINE


def test_ordinary_terziario_decisions_record_both_rates_and_bases() -> None:
    """INPS circ. 208/2001: 1,783.75 rounds to 1,784 EUR.

    Terziario INPS tables: worker 1,784 x 0.0975667 = 174.06;
    employer contributions on 1,783.75 x 0.3011333 = 537.22 EUR.
    D.L. 463/1983 art. 7: 26 x 58.13 = 1,511.38, below actual pay.
    """
    common: dict[str, Decimal | str] = {
        "base": D("1784"),
        "ytd_base": D(0),
        "ivs_ceiling": "not_applied",
        "actual_base": D("1783.75"),
        "minimum_base": "none",
        "minimum_base_bound": D("1511.38"),
        "minimum_base_reason": "above_minimum",
    }
    _check(
        regular_period(),
        reason="rates_applied",
        rule="inps/2026/terziario:inps",
        document="inps-circolare-117-2022-allegato-1",
        status=(CalculationStatus.PROVISIONAL, CalculationStatus.FINAL),
        inputs=({**common, "rate": D("0.0975667")}, {**common, "rate": D("0.3011333")}),
        amounts=(D("174.06"), D("537.22")),
    )


def test_domestic_hours_have_flat_contributions_not_percentage_rates() -> None:
    """INPS circ. 9/2026: 25 weekly hours, 108 paid hours.

    Domestic non-resident B, art. 14: 7.01 x 25 x 52 / 12 = 759.42;
    108 hours above 24 per week cost 0.31 worker and 0.93 employer
    per hour, hence 33.48 and 100.44 EUR (INPS circ. 9/2026).
    """
    result = regular_period(
        employment=Employment(
            ccnl_id=DOMESTIC,
            level_code="B",
            contract_type=Permanent(),
            weekly_hours=WeeklyHours(D(25)),
        ),
        contributable_hours=ContributableHours(D(108)),
    )
    _check(
        result,
        reason="domestic_hourly_rates",
        rule="inps/2026/lavoro-domestico:domestic_contributions",
        document="inps-circolare-9-2026",
        status=(CalculationStatus.FINAL, CalculationStatus.FINAL),
        inputs=({"base": D(759)}, {"base": D(759)}),
        amounts=(D("33.48"), D("100.44")),
    )


def _industry(history: ContributionHistory | None) -> PeriodResult:
    """Return June 2026 after 130,000 EUR of prior INPS pay.

    Returns:
        The June payroll with the stated contribution history.
    """
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=6),
            payment_date=date(2026, 6, 26),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            opening_state=PeriodState(
                accrual=EmploymentAccrualState(
                    inps_bases=(InpsBaseYtd(2026, D(130000)),)
                )
            ),
            contribution_history=history,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def test_ivs_ceiling_explains_known_and_unknown_history() -> None:
    """L. 335/1995 art. 2 c. 18: 130,000 exceeds 122,295 EUR.

    June's 2,211.43 rounds to 2,211. Post-1995 pays only CIGS:
    2,211 x 0.003 = 6.63 worker, employer non-IVS = 165.16.
    Without enrolment history neither contribution is determined.
    """
    common: dict[str, Decimal | str] = {
        "base": D(2211),
        "ytd_base": D(130000),
        "actual_base": D("2211.43"),
        "minimum_base": "none",
        "minimum_base_bound": D("1511.38"),
        "minimum_base_reason": "above_minimum",
    }
    for history, ceiling, status, amounts in (
        (
            ContributionHistory(first_enrolled_on=date(2001, 9, 1)),
            "applied",
            CalculationStatus.PROVISIONAL,
            (D("6.63"), D("165.16")),
        ),
        (None, "undetermined", CalculationStatus.INCOMPLETE, (None, None)),
    ):
        shared = {**common, "ivs_ceiling": ceiling}
        _check(
            _industry(history),
            reason="rates_applied",
            rule="inps/2026/industria:inps",
            document="inps-circolare-194-2014-allegato-1",
            status=(status, status),
            inputs=({**shared, "rate": D("0.0949")}, {**shared, "rate": D("0.3128")}),
            amounts=amounts,
        )


def test_agricultural_daily_minimum_is_recorded_on_both_sides() -> None:
    """D.L. 463/1983 art. 7 c. 5: 26 x 51.70 = 1,344.20 EUR.

    Area3 actual pay 991.85 + 38.15 holiday = 1,030 EUR, below
    the floor. INPS circ. 208/2001 rounds the floor to 1,344 EUR:
    1,344 x 8.84% = 118.81 and 1,344 x 25.453% = 342.09 EUR.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area3",
            category=WorkerCategory.OPERAIO,
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=PeriodState.zero(),
            tfr_treasury_fund=False,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    common: dict[str, Decimal | str] = {
        "base": D(1344),
        "ytd_base": D(0),
        "ivs_ceiling": "not_applied",
        "actual_base": D(1030),
        "minimum_base": D("1344.20"),
        "minimum_base_bound": D("1344.20"),
        "minimum_base_reason": "raised_to_minimum",
    }
    _check(
        result,
        reason="rates_applied",
        rule="inps/2026/agricoltura:inps",
        document="inps-circolare-43-2026-allegato-1",
        status=(CalculationStatus.PROVISIONAL, CalculationStatus.PROVISIONAL),
        inputs=({**common, "rate": D("0.0884")}, {**common, "rate": D("0.25453")}),
        amounts=(D("118.81"), D("342.09")),
    )


def test_missing_presence_days_blocks_both_agricultural_contributions() -> None:
    """D.L. 463/1983 art. 7 c. 5: 26 x 51.70 = 1,344.20 EUR.

    Area2 OTD, 100 hours: pay 1,026.73 is below that bound, but
    without presence days the daily minimum cannot be determined.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area2",
            category=WorkerCategory.OPERAIO,
            contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE),
            weekly_hours=WeeklyHours(D(39)),
            full_time_weekly_hours=WeeklyHours(D(39)),
            ordinary_hours_worked=ContributableHours(D(100)),
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=PeriodState.zero(),
            tfr_treasury_fund=False,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    common: dict[str, Decimal | str] = {
        "base": D(1027),
        "ytd_base": D(0),
        "ivs_ceiling": "not_applied",
        "actual_base": D("1026.73"),
        "minimum_base": "none",
        "minimum_base_bound": D("1344.20"),
        "minimum_base_reason": "presence_days_unknown",
    }
    _check(
        result,
        reason="minimum_base_undetermined",
        rule="inps/2026/agricoltura:inps",
        document="inps-circolare-43-2026-allegato-1",
        status=(CalculationStatus.INCOMPLETE, CalculationStatus.INCOMPLETE),
        inputs=(
            {**common, "rate": D("0.0884")},
            {
                **common,
                "rate": D("0.25253"),
                "naspi_surcharge": "exempt_category",
                "naspi_surcharge_rate": D(0),
                "naspi_renewals": D(0),
            },
        ),
        amounts=(None, None),
    )
    (issue,) = (i for i in result.issues if i.code == ISSUE_CODE)
    assert issue.fact == "presence_days"
