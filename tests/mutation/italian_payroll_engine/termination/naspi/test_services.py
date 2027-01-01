"""The rules the NASpI contribution of an end of employment reports."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.inputs import (
    CollectiveDismissal,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
)
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.termination.naspi import rules as dismissal_rules
from italian_payroll_engine.termination.naspi.loaders import load_naspi_dismissal_rules
from italian_payroll_engine.termination.naspi.rules import naspi_rules
from italian_payroll_engine.termination.naspi.services import (
    _case_issue,
    naspi_dismissal,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
    from italian_payroll_engine.termination.naspi.models import NaspiDismissalRules

_NAME = "law/2026/naspi-dismissal"


def _rules(
    case: NaspiCase | CollectiveDismissal | None, year: int = 2026
) -> dict[str, RuleProvenance]:
    period = EmploymentPeriod(
        date(2016, 1, 1), date(year, 3, 10), TerminationCause.DISMISSAL, False, case
    )
    ctx = SimpleNamespace(request=SimpleNamespace(employment_period=period))
    return dict(naspi_rules(ctx))  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("case", "keys"),
    [
        (None, ("rate", "monthly_maximum")),
        (NaspiCase.ORDINARY, ("rate", "monthly_maximum")),
        (CollectiveDismissal(True, False), ("rate", "monthly_maximum")),
        (CollectiveDismissal(True, True), ("collective_rate", "monthly_maximum")),
        (
            CollectiveDismissal(False, False),
            ("rate", "monthly_maximum", "no_agreement_multiplier"),
        ),
        (
            CollectiveDismissal(False, True),
            ("collective_rate", "monthly_maximum", "no_agreement_multiplier"),
        ),
    ],
)
def test_the_rules_of_the_case_are_reported(
    case: NaspiCase | CollectiveDismissal | None, keys: tuple[str, ...]
) -> None:
    """The 82% and the multiplier only when the case uses them."""
    rules = load_naspi_dismissal_rules(2026)
    assert rules is not None

    found = _rules(case)

    assert list(found) == [f"{_NAME}:{key}" for key in keys]
    assert found == {f"{_NAME}:{key}": getattr(rules, key).provenance for key in keys}


def test_rules_without_identity_use_the_year_of_the_end(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The rate and maximum keep their sources even without bundle identity."""
    rules = load_naspi_dismissal_rules(2026)
    assert rules is not None
    anonymous = rules.model_copy(update={"ruleset": None})

    def load(year: int) -> NaspiDismissalRules:
        assert year == 2026
        return anonymous

    monkeypatch.setattr(dismissal_rules, "load_naspi_dismissal_rules", load)
    assert _rules(None) == {
        f"{_NAME}:rate": rules.rate.provenance,
        f"{_NAME}:monthly_maximum": rules.monthly_maximum.provenance,
    }


def test_a_year_without_rules_reports_none() -> None:
    """2027 has no NASpI maximum yet."""
    assert _rules(None, 2027) == {}


def test_a_case_not_stated_is_a_missing_fact_of_the_contribution() -> None:
    """The issue names the capability, the fact and why it is raised."""
    issue = _case_issue()

    assert (issue.capability, issue.fact) == ("naspi_dismissal", "naspi_case")
    assert issue.cause is IssueCause.FACT
    assert issue.status is CalculationStatus.PROVISIONAL


@pytest.mark.parametrize(
    ("cause", "case", "expected", "status"),
    [
        (TerminationCause.DISMISSAL, None, "649.73", CalculationStatus.PROVISIONAL),
        (TerminationCause.RESIGNATION, None, "0", CalculationStatus.PROVISIONAL),
        (
            TerminationCause.RESIGNATION,
            NaspiCase.ORDINARY,
            "0",
            CalculationStatus.FINAL,
        ),
        (
            TerminationCause.RESIGNATION,
            NaspiCase.PROTECTED_MATERNITY,
            "649.73",
            CalculationStatus.FINAL,
        ),
    ],
)
def test_dismissal_service_preserves_status_before_result_assembly(
    cause: TerminationCause,
    case: NaspiCase | None,
    expected: str,
    status: CalculationStatus,
) -> None:
    """Twelve months at 41% of €1,584.70 yield €649.73 when due."""
    ended = date(2026, 3, 10)
    period = EmploymentPeriod(date(2025, 3, 10), ended, cause, False, case)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                employment_period=period, contract_type=Permanent()
            ),
            contract=SimpleNamespace(
                year_rules=load_year_rules(2026, TaxSector.INDUSTRIA, 20),
                tctx=SimpleNamespace(payment=ended),
            ),
            cp=CompetencePeriod(year=2026, month=3),
            resolver=bundled_policies(),
            policy_context=PolicyContext(2026, ended),
            opening=PeriodState.zero(),
            fiscal_year=2026,
            run_id="march",
            closes_employment=True,
        ),
    )
    result = naspi_dismissal(ctx)
    (decision,) = result.decisions
    assert (decision.status, decision.amount) == (status, Decimal(expected))
    assert tuple(entry.amount for entry in result.entries) == (
        (Decimal(expected),) if expected != "0" else ()
    )
    assert tuple(issue.fact for issue in result.issues) == (
        ("naspi_case",) if case is None else ()
    )
