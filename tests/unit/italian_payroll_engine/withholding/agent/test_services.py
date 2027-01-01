"""Taxable income is still tracked without a withholding agent."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import contribute, resolve_terms
from italian_payroll_engine.withholding.agent.services import (
    _decisions,
    untaxed_amounts,
)

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput

_D = Decimal


def test_untaxed_run_keeps_taxable_pension_and_the_tfr_issue() -> None:
    """€2,000 + €300 PdR - €240 INPS + €10 separate INPS - €20 = €2,050 taxable."""
    inp = cast(
        "_AmountsInput",
        SimpleNamespace(
            rules=SimpleNamespace(
                year=2026, inps=SimpleNamespace(base_whole_euro=True)
            ),
            monthly_gross=_D(2000),
            event_substitute_base=_D(300),
            event_apart_inps_base=_D(100),
            event_inps_base=_D(400),
            event_irpef_base=_D(0),
            event_separate_base=_D(0),
            upcoming_gross=_D(0),
            upcoming_elements=_D(0),
            upcoming_substitute=_D(0),
            impatriati=None,
            additional_month=False,
            opening=SimpleNamespace(
                earnings=SimpleNamespace(taxable=_D(10_000), pension_deducted=_D(0))
            ),
        ),
    )
    terms = resolve_terms(
        load_ccnl("tabacco-apti"),
        PensionFundEnrolment("ALIFOND", _D("0.01"), tfr_to_fund=False),
        None,
        date(2026, 3, 1),
        ComplementaryPensionRules(deduction_cap=_D(5300), solidarity_rate=_D("0.10")),
        apprentice=False,
    )
    pension = contribute(terms, _D(2000), _D(0))
    amounts, tax = untaxed_amounts(
        inp,
        ContributionBreakdown(employee=_D(240), employer=_D(600), components=()),
        _D("0.10"),
        TfrAccrual(_D(148), treasury_fund=None),
        pension,
    )
    assert (
        amounts.monthly_gross,
        amounts.period_taxable,
        amounts.projected_taxable,
    ) == (_D(2000), _D(2050), _D(12_050))
    assert amounts.apart_inps == _D(10)
    assert amounts.pension == pension
    (issue,) = amounts.issues
    assert issue.fact == "tfr_treasury_fund"
    assert (
        amounts.period_irpef
        == amounts.period_substitute_tax
        == tax.withholding_due
        == _D(0)
    )
    (pdr,) = (d for d in amounts.decisions if d.capability == "bonus_pdr")
    assert pdr.inputs == {"eligible_amount": _D(0), "ordinary_amount": _D(300)}


@pytest.mark.parametrize("pdr", [0, 300])
def test_a_bonus_is_recorded_only_when_paid(pdr: int) -> None:
    """The skipped taxes always; the PdR that stays ordinary income when due."""
    inp = cast(
        "_AmountsInput",
        SimpleNamespace(
            rules=SimpleNamespace(year=2026), event_substitute_base=_D(pdr)
        ),
    )

    capabilities = [d.capability for d in _decisions(inp)]

    assert ("bonus_pdr" in capabilities) is bool(pdr)
    assert "irpef" in capabilities
