"""A provisional municipal threshold keeps the zero it gives provisional.

Appiano sulla Strada del Vino (A332): the bundled 2026 table carries from
2025 an exemption threshold of 25,000 euro whose record is ``assumed``.  A
taxable income of 21,927.83 is below it: no surtax is due, but the result
stays provisional, with the prior-year-rates issue, until the 2026 list is
closed; with a closed record the zero is final.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.provenance.source.rule.models import ProvenanceStatus
from ccnl_engine.surtax.loaders import load_surtax_rules
from ccnl_engine.surtax.stage.rules import SurtaxOutcome, compute_surtax

if TYPE_CHECKING:
    from ccnl_engine.surtax.models import SurtaxRules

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
    rules = load_surtax_rules(2026)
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
    """The same row from a closed list: below the threshold, final."""
    rules = load_surtax_rules(2026)
    entry = rules.comunale["A332"]
    assert entry.provenance is not None
    closed = entry.model_copy(
        update={
            "provenance": entry.provenance.model_copy(
                update={"status": ProvenanceStatus.VERIFIED}
            )
        }
    )
    final = rules.model_copy(update={"comunale": {**rules.comunale, "A332": closed}})

    (decision,) = _appiano(final).decisions

    assert (decision.reason_code, decision.status) == (
        "below_exemption_threshold",
        CalculationStatus.FINAL,
    )
