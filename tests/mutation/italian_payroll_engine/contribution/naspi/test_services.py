"""The NASpI surcharge in the ``inps_employer`` decision and the issues of a run."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.contribution.naspi.services import (
    ISSUE_CODE,
    run_naspi_surcharge,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.integration.italian_payroll_engine.period.builders import (
    period_request,
)
from tests.unit.italian_payroll_engine.builders import make_domestic_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult


def _run(contract: Permanent | FixedTerm) -> PeriodResult:
    return calculate_period(
        period_request(contract_type=contract),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _employer(result: PeriodResult) -> CalculationDecision:
    (decision,) = (d for d in result.decisions if d.capability == "inps_employer")
    return decision


def _naspi_issues(result: PeriodResult) -> list[str | None]:
    return [i.fact for i in result.issues if i.code == ISSUE_CODE]


def test_permanent_decision_says_nothing_of_the_surcharge() -> None:
    """A permanent contract has no surcharge input and no issue."""
    result = _run(Permanent())

    assert "naspi_surcharge" not in _employer(result).inputs
    assert _naspi_issues(result) == []


def test_charged_surcharge_is_recorded() -> None:
    """Metalmeccanico C3, fixed term renewed twice: 1.4% + 2 x 0.5% (c. 28)."""
    contract = FixedTerm(renewals=2, naspi_exclusion=NaspiExclusion.NONE)
    result = _run(contract)
    decision = _employer(result)

    assert decision.inputs["naspi_surcharge"] == "charged"
    assert decision.inputs["naspi_surcharge_rate"] == Decimal("0.024")
    assert decision.inputs["naspi_renewals"] == Decimal(2)
    assert decision.amount is not None
    assert _naspi_issues(result) == []


def test_excluded_surcharge_is_recorded() -> None:
    """A seasonal fixed term (c. 29 lett. b) is charged no surcharge."""
    result = _run(FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL))
    decision = _employer(result)

    assert decision.inputs["naspi_surcharge"] == "excluded"
    assert decision.inputs["naspi_surcharge_rate"] == Decimal(0)


def test_unknown_exclusion_leaves_the_employer_amount_undetermined() -> None:
    """The decision has no amount, and an incomplete issue names the fact."""
    result = _run(FixedTerm(renewals=0))
    decision = _employer(result)
    (issue,) = (i for i in result.issues if i.code == ISSUE_CODE)

    assert decision.amount is None
    assert decision.status is CalculationStatus.INCOMPLETE
    assert (issue.fact, issue.capability) == ("naspi_exclusion", "inps_employer")
    assert (
        decision.inputs["naspi_surcharge_rate"],
        decision.inputs["naspi_renewals"],
    ) == (Decimal("0.014"), Decimal(0))
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.source is not None


def test_domestic_run_excludes_the_renewal_increase() -> None:
    """Two renewals leave the domestic surcharge at 1.4%, not 2.4%."""
    rules = make_domestic_year_rules()
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                contract_type=FixedTerm(renewals=2, naspi_exclusion=NaspiExclusion.NONE)
            ),
            contract=SimpleNamespace(year_rules=rules),
            worker_category=None,
        ),
    )
    surcharge = run_naspi_surcharge(ctx)
    assert (surcharge.rate, surcharge.renewals, surcharge.missing_fact) == (
        Decimal("0.014"),
        0,
        None,
    )
