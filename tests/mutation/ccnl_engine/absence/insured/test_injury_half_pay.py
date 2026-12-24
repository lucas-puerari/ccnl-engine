"""Which injury bands are netted apart from the INAIL indemnity."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.absence.insured.injury_integration import netted_apart
from ccnl_engine.absence.insured.loaders import load_insured_absence_rates
from ccnl_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.models import InjuryRules

_RATES = load_insured_absence_rates().injury


def _rules(*rates: str, inail: bool = True) -> InjuryRules:
    work_rules = load_ccnl("organizzazioni-allevatori-aia").work_rules
    assert work_rules is not None
    clause = work_rules.insured_absence
    assert clause is not None
    assert clause.injury is not None
    injury = clause.injury
    band = injury.integration_bands[0]
    return injury.model_copy(
        update={
            "inail_indemnity": inail,
            "integration_bands": tuple(
                band.model_copy(update={"day_from": 1 + 90 * n, "rate": Decimal(rate)})
                for n, rate in enumerate(rates)
            ),
        }
    )


@pytest.mark.parametrize("rate", ["0.5", "0.6667", "0.75"])
def test_a_reduced_pay_band_is_netted_apart(rate: str) -> None:
    """INAIL pays up to 75%: the full pay in one part, the rest in the other."""
    parts = netted_apart(_rules("1", rate, "0"), _RATES)

    assert [[b.rate for b in p.integration_bands] for p in parts] == [
        [Decimal(1), Decimal(0), Decimal(0)],
        [Decimal(0), Decimal(rate), Decimal(0)],
    ]


@pytest.mark.parametrize(
    "rules",
    [
        _rules("0.8", "0.9"),
        _rules("1", "0"),
        _rules("1", "0.5", inail=False),
    ],
    ids=["above_the_inail_rate", "ended", "no_inail_indemnity"],
)
def test_the_other_bands_stay_together(rules: InjuryRules) -> None:
    """One part, the rules as they are."""
    assert netted_apart(rules, _RATES) == (rules,)
