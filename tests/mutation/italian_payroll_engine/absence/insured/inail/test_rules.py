"""Which injury bands are netted apart from the INAIL indemnity."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.inail.rules import netted_apart
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InjuryRules
    from italian_payroll_engine.absence.insured.rules import MonthPay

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


def _grossed(insurer: Decimal, *, net_basis: bool) -> Decimal:
    return insurer / Decimal("0.9") if net_basis else insurer


def _netted(
    rules: InjuryRules, day: int, extra_months: int = 0
) -> tuple[InjuryRules, ...]:
    """Return the parts of a run that ends ``day`` days after the injury.

    Returns:
        The result of :func:`netted_apart`, the worker paying 10% to INPS.
    """
    on = date(2026, 1, 9)
    pay = cast("MonthPay", SimpleNamespace(grossed=_grossed, extra_months=extra_months))
    return netted_apart(rules, _RATES, pay, on, on + timedelta(days=day))


@pytest.mark.parametrize("rate", ["0.5", "0.6667", "0.75", "0.875"])
def test_a_reduced_pay_band_is_netted_apart(rate: str) -> None:
    """INAIL covers 75% x 7 / 6 = 87.5%: the full pay in one part, the rest apart."""
    parts = _netted(_rules("1", rate, "0"), 120)

    assert [[b.rate for b in p.integration_bands] for p in parts] == [
        [Decimal(1), Decimal(0), Decimal(0)],
        [Decimal(0), Decimal(rate), Decimal(0)],
    ]


def test_what_inail_covers_of_the_net_pay_is_more() -> None:
    """87.5% paid net stand for 97.2% gross: 97% is apart, 98% is not."""
    apart = _rules("1", "0.97").model_copy(update={"net_basis": True})
    together = _rules("1", "0.98").model_copy(update={"net_basis": True})

    assert len(_netted(apart, 120)) == 2
    assert _netted(together, 120) == (together,)


def test_the_twelfths_of_the_extra_months_cover_more() -> None:
    """With the 13th and the 14th 87.5% becomes 102.08%: 98% is apart."""
    assert len(_netted(_rules("1", "0.98"), 120, 2)) == 2
    assert len(_netted(_rules("1", "0.98"), 120)) == 1
    withheld = _rules("1", "0.98").model_copy(update={"extra_months_withheld": True})
    assert _netted(withheld, 120, 2) == (withheld,)


def test_the_whole_pay_is_never_netted_with_a_reduced_one() -> None:
    """INAIL is above the whole pay too, whose days keep their own top-up."""
    rules = _rules("1", "0.5")
    first, reduced = rules.integration_bands
    bands = first, reduced.model_copy(update={"day_from": 110})
    parts = _netted(rules.model_copy(update={"integration_bands": bands}), 120, 2)

    assert [[b.rate for b in p.integration_bands] for p in parts] == [
        [Decimal(1), Decimal(0)],
        [Decimal(0), Decimal("0.5")],
    ]


@pytest.mark.parametrize(("day", "parts"), [(90, 1), (91, 2)])
def test_the_inail_rate_is_the_one_of_the_last_day_of_the_run(
    day: int, parts: int
) -> None:
    """60% covers 70% of the week to the 90th day, 75% covers 87.5% from the 91st."""
    rules = _rules("1", "0.8")
    bands = (
        rules.integration_bands[0],
        rules.integration_bands[1].model_copy(update={"day_from": 80}),
    )
    rules = rules.model_copy(update={"integration_bands": bands})

    assert len(_netted(rules, day)) == parts


def test_a_band_ends_on_the_day_before_the_next() -> None:
    """80% to the 90th day, when INAIL pays 60%: not covered, whatever the run."""
    assert len(_netted(_rules("0.8", "1"), 120)) == 1
    rules = _rules("0.8", "1")
    first, last = rules.integration_bands
    bands = first, last.model_copy(update={"day_from": 92})
    assert len(_netted(rules.model_copy(update={"integration_bands": bands}), 120)) == 2


def test_a_run_of_the_waiting_days_takes_the_first_inail_rate() -> None:
    """Three days after the injury INAIL has no rate yet: 60% covers the 70%."""
    assert len(_netted(_rules("0.7", "1"), 3)) == 2


@pytest.mark.parametrize(
    "rules",
    [
        _rules("0.88", "0.9"),
        _rules("1", "0"),
        _rules("1", "0.5", inail=False),
        _rules(),
    ],
    ids=["above_what_inail_covers", "ended", "no_inail_indemnity", "no_bands"],
)
def test_the_other_bands_stay_together(rules: InjuryRules) -> None:
    """One part, the rules as they are."""
    assert _netted(rules, 120) == (rules,)
