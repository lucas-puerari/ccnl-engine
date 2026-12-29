"""Veneto: the 0.9% regional rate of a taxpayer with a disability.

L.R. Veneto 19/2005 art. 1 c. 5 (MEF, addizionale regionale 2026): 0.9% on
the whole taxable income up to 50,000 euro for a taxpayer with a disability.
On a taxable income of 21,927.83 the ordinary 1.23% gives 269.71; the
declared disability gives 21,927.83 x 0.9% = 197.35.  Above 50,000 the
brackets apply; a disabled dependent alone leaves the result provisional,
since the MEF ties that case to the income of who has the dependent.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.family.inputs import (
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.surtax.loaders import load_surtax_rules
from italian_payroll_engine.surtax.stage.rules import compute_surtax
from tests.integration.italian_payroll_engine.family.builders import declared_dependent

_DISABLED = FamilyComposition(taxpayer_disabled=True)


def _veneto(income: str, family: FamilyComposition | None) -> tuple[Decimal, str, str]:
    outcome = compute_surtax(
        Decimal(income),
        load_surtax_rules(2026),
        regione="IT-34",
        comune_belfiore=None,
        irpef_due=Decimal(1),
        family_composition=family,
    )
    (decision,) = outcome.decisions
    assert decision.amount is not None
    return decision.amount, decision.reason_code, decision.status.value


@pytest.mark.parametrize(
    ("income", "family", "expected"),
    [
        ("21927.83", None, ("269.71", "table_applied", "final")),
        ("21927.83", _DISABLED, ("197.35", "table_applied", "final")),
        ("50000", _DISABLED, ("450.00", "table_applied", "final")),
        ("50000.01", _DISABLED, ("615.00", "table_applied", "final")),
    ],
    ids=["ordinary", "disabled", "at_the_limit", "above_the_limit"],
)
def test_the_taxpayer_disability_takes_the_reduced_rate(
    income: str, family: FamilyComposition | None, expected: tuple[str, str, str]
) -> None:
    """0.9% up to 50,000 for a declared disability, 1.23% otherwise."""
    amount, reason, status = _veneto(income, family)

    assert (str(amount), reason, status) == expected


def test_a_disabled_dependent_alone_stays_provisional() -> None:
    """The family case keeps the ordinary rate, flagged as provisional."""
    dependent = declared_dependent(DependentRelationship.ASCENDANT, disabled=True)
    amount, reason, status = _veneto(
        "21927.83", FamilyComposition(dependents=(dependent,))
    )

    assert (str(amount), reason, status) == (
        "269.71",
        "dependent_provisions_not_applied",
        CalculationStatus.PROVISIONAL.value,
    )
