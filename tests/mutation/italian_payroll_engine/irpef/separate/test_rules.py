"""Separate taxation rule of arrears in force per tax year.

Normattiva, accessed 2026-10-09: the testo unico of D.Lgs. 19 giugno 2026
n. 117 carries art. 17 TUIR as its art. 19 ("Tassazione separata (articolo
17 decreto del Presidente della Repubblica 22 dicembre 1986, n. 917 ...)")
and art. 21 TUIR as its art. 23; it applies from 1 January 2027.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.irpef.separate.rules import separate_rate, separate_tax_rule
from italian_payroll_engine.types import Bracket


@pytest.mark.parametrize(
    ("tax_year", "rule", "citation", "rate_citation"),
    [
        (2026, "tuir-art17-c1-b", "art. 17 c. 1 lett. b TUIR", "art. 21 c. 1 TUIR"),
        (
            2027,
            "dlgs117-2026-art19-c1-b",
            "art. 19 c. 1 lett. b D.Lgs. 117/2026",
            "art. 23 c. 1 D.Lgs. 117/2026",
        ),
    ],
)
def test_rule_follows_the_norm_in_force(
    tax_year: int, rule: str, citation: str, rate_citation: str
) -> None:
    """Art. 17 TUIR until 2026, art. 19 D.Lgs. 117/2026 from 2027."""
    law = separate_tax_rule(tax_year)

    assert law.rule == rule
    assert law.citation == citation
    assert law.rate_citation == rate_citation


@pytest.mark.parametrize(("prior_income", "rate"), [(0, "0.23"), (2, "0.28")])
def test_a_positive_biennium_uses_the_average_rate(
    prior_income: int, rate: str
) -> None:
    """At €1 average income, half is taxed at 23% and half at 33%, giving 28%."""
    brackets = (
        Bracket(Decimal("0.50"), Decimal("0.23")),
        Bracket(None, Decimal("0.33")),
    )
    assert separate_rate((Decimal(0), Decimal(prior_income)), brackets) == Decimal(rate)
