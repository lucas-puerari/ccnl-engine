"""Amounts, coverage and audit details for the INAIL premium on a fixed base."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.inail.services import inail_premium
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.integration.italian_payroll_engine.period.builders import period_request

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.inail.services import InailPremium


def _rated_premium(
    *, ccnl: str = "metalmeccanico-federmeccanica", level: str = "C3"
) -> InailPremium:
    """Evaluate the premium with a stated employer rate of 9.5 per mille.

    Returns:
        The premium on a EUR 100 base for a March 2026 run.
    """
    request = replace(
        period_request(month=3, ccnl=ccnl, level=level),
        employer=EmployerProfile(headcount=Headcount(50), inail_rate=Decimal("9.5")),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    return inail_premium(ctx, Decimal(100))


def test_agricultural_premium_is_the_sector_share_of_the_base() -> None:
    """The 2026 operaio share is 8.5%: EUR 123 times 0.085 is EUR 10.455."""
    request = replace(
        period_request(month=3, ccnl="operai-agricoli-florovivaisti", level="Area2"),
        category=WorkerCategory.OPERAIO,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    (entry,) = inail_premium(ctx, Decimal(123)).entries

    assert entry.amount == Decimal("10.46")


def test_enpaia_coverage_overrides_a_stated_inail_rate() -> None:
    """The agricultural staff agreement assigns workplace injury to ENPAIA."""
    result = _rated_premium(ccnl="impiegati-tecnici-agricoli", level="6")

    assert result.items == ()
    assert result.entries == ()


def test_enpaia_coverage_records_the_other_insurer_position() -> None:
    """The decision records why the premium was ruled out."""
    (decision,) = _rated_premium(ccnl="impiegati-tecnici-agricoli", level="6").decisions

    assert decision.inputs["inail_position"] == "other_insurer"


def test_accrued_premium_records_the_fiscal_year_as_rule_version() -> None:
    """The decision versions the rule by the fiscal year of the run."""
    (decision,) = _rated_premium().decisions

    assert decision.rule_version == "2026"


def test_accrued_premium_item_represents_one_charge() -> None:
    """One employer contribution item carries the run's whole premium."""
    (item,) = _rated_premium().items

    assert item.quantity == Decimal(1)


def test_accrued_premium_entry_records_the_employer_contribution_policy() -> None:
    """The posting identifies the bundled policy for employer contributions."""
    (entry,) = _rated_premium().entries

    assert entry.policy_decision_id == "it/contribution/employer"


def test_accrued_premium_item_cites_the_statutory_basis() -> None:
    """The item cites art. 29 of DPR 1124/1965 as its legal source."""
    (item,) = _rated_premium().items

    assert item.source == "DPR 1124/1965 art. 29"
