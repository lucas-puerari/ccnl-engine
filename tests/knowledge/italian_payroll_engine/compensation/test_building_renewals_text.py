"""The 5% on the renewals of 2025 of four building CCNLs, read in their tables.

L. 199/2025 art. 1 c. 7: the increment of March 2026 is the minimo of the month
less the minimo before the renewal.

- Industry and cooperatives: allegato 17 of the accord of 3 March 2022, column
  01/07/2023, and allegato 10 of the accord of 21 February 2025 (01/02/2025 and
  01/03/2026).  Level IV: 112.00 + 70.00 and 109.20 + 68.25.
- Artisans: Allegato A of the CCNL of 20 May 2025 (01/05/2025 and 01/01/2026).
  Level 4: 104.25 + 48.65.
- Confapi Aniem: Allegato B of the CCNL of 15 April 2025 (01/04/2025).  Level
  IV: 140.00.

An operaio is paid by the hour: 168 hours of 173 take that part of it.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.legal_scenario

#: CCNL, then by level the increments of the tranches paid in March 2026.
_TRANCHES: dict[str, dict[str, tuple[str, ...]]] = {
    "edilizia-artigianato-cna": {
        "1": ("75.00", "35.00"),
        "2": ("86.25", "40.25"),
        "3": ("97.50", "45.50"),
        "4": ("104.25", "48.65"),
        "5": ("112.50", "52.50"),
        "6": ("135.00", "63.00"),
        "7": ("153.75", "71.75"),
        "7Q": ("153.75", "71.75"),
    },
    "edilizia-pmi-confapi-aniem": {
        "1": ("100.00",),
        "2": ("117.00",),
        "3": ("130.00",),
        "4": ("140.00",),
        "5": ("150.00",),
        "6": ("180.00",),
        "7": ("200.00",),
    },
    "edilizia-cooperative-ancpl": {
        "1": ("80.00", "50.00"),
        "2": ("91.20", "57.00"),
        "3": ("101.60", "63.50"),
        "4": ("109.20", "68.25"),
        "5": ("122.40", "76.50"),
        "6": ("144.00", "90.00"),
        "7": ("168.00", "105.00"),
        "7Q": ("168.00", "105.00"),
        "8": ("200.00", "125.00"),
        "8Q": ("200.00", "125.00"),
    },
}


@pytest.mark.parametrize(
    ("ccnl_id", "level"),
    [(ccnl_id, level) for ccnl_id, levels in _TRANCHES.items() for level in levels],
)
def test_the_increment_of_a_clerk_is_the_sum_of_the_tranches(
    ccnl_id: str, level: str
) -> None:
    """The 5% is on the tranches the accord prints, whatever the level."""
    category = "quadro" if level.endswith("Q") else "impiegato"
    result = building_payslip(f"{ccnl_id} {level} {category}")
    (decision,) = (
        d for d in result.decisions if d.capability == "rinnovo_substitute_tax"
    )

    assert decision.reason_code == "renewal_increment_in_minimum_taxed"
    assert decision.inputs["increment"] == sum(
        map(Decimal, _TRANCHES[ccnl_id][level]), Decimal(0)
    )


@pytest.mark.parametrize(
    ("worker", "increment", "tax"),
    [
        pytest.param("edilizia-ance 1 operaio", "126.27", "6.31", id="ance-1"),
        pytest.param("edilizia-ance 2 operaio", "147.77", "7.39", id="ance-2"),
        pytest.param("edilizia-ance 3 operaio", "164.19", "8.21", id="ance-3"),
        pytest.param("edilizia-ance 4 operaio", "176.70", "8.84", id="ance-4"),
        pytest.param(
            "edilizia-ance 4 operaio caposquadra", "194.38", "9.72", id="caposquadra"
        ),
        pytest.param("edilizia-artigianato-cna 4 operaio", "148.48", "7.42", id="cna"),
        pytest.param(
            "edilizia-pmi-confapi-aniem 4 operaio", "135.95", "6.80", id="confapi"
        ),
        pytest.param(
            "edilizia-cooperative-ancpl 4 operaio", "172.32", "8.62", id="cooperative"
        ),
    ],
)
def test_the_increment_of_an_operaio_follows_the_hours_paid(
    worker: str, increment: str, tax: str
) -> None:
    """168 hours of 173: 130.00, 152.10, 169.00 and 182.00 in the industry.

    The caposquadra has 10% more: 182.00 + 18.20.
    """
    decisions = [
        d
        for d in building_payslip(worker, hours=168).decisions
        if d.capability == "rinnovo_substitute_tax"
    ]

    assert sum(Decimal(str(d.inputs["increment"])) for d in decisions) == Decimal(
        increment
    )
    assert sum(d.amount or 0 for d in decisions) == Decimal(tax)


@pytest.mark.parametrize("level", ["D1", "D2"])
def test_a_watchman_stays_provisional(level: str) -> None:
    """No signed accord prints the minimo of July 2023 of the two levels."""
    result = building_payslip(f"edilizia-ance {level} operaio", hours=168)

    assert "renewal_increment_in_minimum_unquantified" in {
        b.detail for b in result.blockers
    }


@pytest.mark.parametrize("ccnl_id", ["edilizia-ance", *_TRANCHES])
def test_every_level_but_the_watchmen_has_its_minimo_before(ccnl_id: str) -> None:
    """A level without it would leave the net of the month provisional."""
    ccnl = load_ccnl(ccnl_id)
    (renewal,) = ccnl.parameters.renewals

    assert {level.code for level in ccnl.levels} - set(renewal.minimum_before) == (
        {"D1", "D2"} if ccnl_id == "edilizia-ance" else set()
    )
