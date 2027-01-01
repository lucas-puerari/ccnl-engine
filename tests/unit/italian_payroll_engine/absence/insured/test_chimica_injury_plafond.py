"""Chimica art. 40 C: the injury top-up, full then half, by seniority.

"intera retribuzione netta per tre mesi e alla metà di essa per successivi
cinque mesi" up to three years of service, four and six up to six, five and
seven over; the injury is counted apart from the sickness ("non sono
cumulabili").  The months are of 30 days: 90 days in full and 150 at half
up to three years. The INAIL daily pay holds the twelfth of the 13th.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.models import InjuryRules
from italian_payroll_engine.catalog.loaders import load_ccnl


def _injury() -> InjuryRules:
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    injury = rules.insured_absence.injury
    assert injury is not None
    return injury


_INJURY = _injury()


def _rates(months: int | None) -> list[tuple[int | None, Decimal]]:
    rules = _INJURY.for_worker(apprentice=False, seniority_months=months)
    assert rules.seniority_bands == ()
    return [(b.day_from, b.rate) for b in rules.integration_bands]


@pytest.mark.parametrize(
    ("months", "half", "none"),
    [
        (None, 91, 241),
        (0, 91, 241),
        (35, 91, 241),
        (36, 121, 301),
        (71, 121, 301),
        (72, 151, 361),
        (200, 151, 361),
    ],
)
def test_the_band_of_the_seniority(months: int | None, half: int, none: int) -> None:
    """Full from day 1, half from the end of the months in full, none after."""
    assert _rates(months) == [(1, Decimal(1)), (half, Decimal("0.5")), (none, 0)]


def test_an_apprentice_takes_the_seniority_bands() -> None:
    """The apprentice is no exception: the bands of the seniority."""
    rules = _INJURY.for_worker(apprentice=True, seniority_months=40)
    assert rules.integration_bands[1].day_from == 121


@pytest.mark.parametrize(
    "update",
    [
        {"integration_rate": Decimal(1)},
        {"integration_bands": [{"day_from": 1, "rate": Decimal(1)}]},
        {
            "seniority_bands": [
                {"seniority_months_from": 12, "bands": [{"day_from": 1, "rate": 1}]}
            ]
        },
        {
            "seniority_bands": [
                {"seniority_months_from": 0, "bands": [{"day_from": 1, "rate": 1}]},
                {"seniority_months_from": 0, "bands": [{"day_from": 1, "rate": 1}]},
            ]
        },
        {
            "seniority_bands": [
                {
                    "seniority_months_from": 0,
                    "bands": [{"day_from": 9, "rate": 1}, {"day_from": 2, "rate": 1}],
                },
            ]
        },
    ],
    ids=["rate", "bands", "not-from-zero", "repeated", "day-order"],
)
def test_the_seniority_bands_are_checked(update: dict[str, object]) -> None:
    """One top-up shape, bands from 0 months, each in day order."""
    with pytest.raises(ValidationError):
        InjuryRules.model_validate(_INJURY.model_dump() | update)
