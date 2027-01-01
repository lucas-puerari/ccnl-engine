"""Category exemptions of the addizionale comunale, typed from the delibera.

Acerra (A024), delibera n. 92/2024 confirmed for 2026: no surtax up to
8,174.00 of lavoro dipendente, 8,500.00 of pension and 5,500.00 of income
assimilated to it; above its threshold the whole income is taxed at 0.8%.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.surtax.loaders import load_surtax_rules
from italian_payroll_engine.surtax.stage.rules import MUNICIPAL_SURTAX, compute_surtax
from italian_payroll_engine.surtax.table.models import CategoryExemption, ComunaleEntry
from italian_payroll_engine.types import Bracket

_RULES = load_surtax_rules(2026)
_ACERRA = _RULES.comunale["A024"]


@pytest.mark.parametrize(
    ("category", "threshold"),
    [("employment", "8174.00"), ("pension", "8500.00"), ("assimilated", "5500.00")],
)
def test_each_category_has_its_threshold(category: str, threshold: str) -> None:
    """Three clauses, three typed thresholds, none left as text."""
    assert _ACERRA.exemption_for(category) == Decimal(threshold)  # type: ignore[arg-type]
    assert _ACERRA.specific_exemptions == ()
    assert all(
        e.source.startswith("Comune di Acerra") for e in _ACERRA.category_exemptions
    )


def test_without_a_clause_the_general_threshold_holds() -> None:
    """A row with no typed clause falls back on its exemption threshold."""
    entry = ComunaleEntry(
        nome="X",
        brackets=(Bracket(up_to=None, rate=Decimal("0.008")),),
        exemption_threshold=Decimal(10000),
        category_exemptions=(
            CategoryExemption(
                category="pension", threshold=Decimal(12000), text="t", source="s"
            ),
            CategoryExemption(
                category="employment", threshold=Decimal(9000), text="t", source="s"
            ),
        ),
    )
    assert entry.exemption_for("employment") == Decimal(10000)
    assert entry.exemption_for("pension") == Decimal(12000)
    assert entry.exemption_for("assimilated") == Decimal(10000)


def _municipal(taxable: str) -> tuple[Decimal | None, set[str]]:
    outcome = compute_surtax(
        Decimal(taxable),
        _RULES,
        regione=None,
        comune_belfiore="A024",
        irpef_due=Decimal(100),
    )
    (decision,) = [d for d in outcome.decisions if d.capability == MUNICIPAL_SURTAX]
    return decision.amount, {i.code for i in outcome.issues}


def test_an_employee_at_the_limit_owes_nothing() -> None:
    """8,174.00 of employment income: exempt, nothing provisional about it."""
    amount, issues = _municipal("8174.00")
    assert amount == 0
    assert not any("specific_exemptions" in code for code in issues)


def test_an_employee_above_the_limit_owes_on_the_whole_income() -> None:
    """8,174.01: 0.8% of the whole income, 65.39; no category notice."""
    amount, issues = _municipal("8174.01")
    assert amount == Decimal("65.39")
    assert not any("specific_exemptions" in code for code in issues)
