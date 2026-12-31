"""A provisional municipal threshold keeps the zero it gives provisional.

Appiano sulla Strada del Vino (A332) exempts up to 25,000 euro.  While the
2026 list was open its row was carried from 2025 with an ``assumed`` record:
a taxable income of 21,927.83 is below the threshold and no surtax is due,
but the result stays provisional, with the prior-year-rates issue.  In the
bundled table, read after the list closed, the zero is final.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.surtax.loaders import load_surtax_rules
from italian_payroll_engine.surtax.stage.rules import SurtaxOutcome, compute_surtax
from tests.integration.italian_payroll_engine.surtax.open_list import open_list

if TYPE_CHECKING:
    from italian_payroll_engine.surtax.models import SurtaxRules

_INCOME = Decimal("21927.83")


def _appiano(rules: SurtaxRules) -> SurtaxOutcome:
    return compute_surtax(
        _INCOME,
        rules,
        regione=None,
        comune_belfiore="A332",
        irpef_due=Decimal(1),
        family_composition=None,
    )


def test_an_assumed_threshold_leaves_the_zero_provisional() -> None:
    """Zero due, provisional, with the issue of the 2025 rates."""
    rules = open_list("A332")
    entry = rules.comunale["A332"]
    assert entry.provenance is not None
    assert entry.provenance.status is ProvenanceStatus.ASSUMED
    assert entry.exemption_for("employment") >= _INCOME

    outcome = _appiano(rules)
    (decision,) = outcome.decisions

    assert (decision.amount, decision.status) == (
        Decimal(0),
        CalculationStatus.PROVISIONAL,
    )
    assert decision.inputs["exemption"] == "below_threshold"
    assert [i.status for i in outcome.issues] == [CalculationStatus.PROVISIONAL]


def test_a_closed_list_makes_the_zero_final() -> None:
    """The same row from the closed list: below the threshold, final."""
    (decision,) = _appiano(load_surtax_rules(2026)).decisions

    assert (decision.reason_code, decision.status) == (
        "below_exemption_threshold",
        CalculationStatus.FINAL,
    )
