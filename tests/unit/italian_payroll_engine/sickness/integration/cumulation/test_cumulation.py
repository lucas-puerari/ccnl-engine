"""The comporto of a fixed-term contract as a part of its planned length.

Autoscuole art. 41 c. 14: a third of the contract, at least 60 days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.sickness.cumulation.dependants.models import (
    DependantsRate,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.contract.models import (
    ContractShareComporto,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)


def _cumulation(ccnl_id: str) -> SicknessCumulation:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.cumulation is not None
    return rules.sickness_rules.cumulation


_AUTOSCUOLE = _cumulation("autoscuole-unasca")


@pytest.mark.parametrize(
    ("months", "days"), [(1, 60), (6, 60), (7, 70), (24, 240)], ids=str
)
def test_a_third_of_the_contract(months: int, days: int) -> None:
    """Months of 30 days; the minimum up to six months."""
    assert _AUTOSCUOLE.fixed_term_cap(months) == days


def test_a_fraction_of_a_day_is_a_day() -> None:
    """A quarter of nine months: 67.5 days, 68."""
    share = _AUTOSCUOLE.fixed_term_comporto_share
    assert share is not None
    assert share.model_copy(update={"divisor": 4}).days(9) == 68


def test_the_planned_length_is_needed() -> None:
    """Without it the end of the pay is not known."""
    with pytest.raises(MissingRequiredFactError) as error:
        _AUTOSCUOLE.fixed_term_cap(None)
    assert str(error.value).startswith(
        "the CCNL sets the comporto of a fixed-term contract, and with it the end "
        "of the sick pay, as a part of its planned length: state "
        "FixedTerm.planned_months"
    )
    assert error.value.feature == "sickness"
    assert error.value.remediation == (
        "State the planned length of the contract in months."
    )


def test_the_other_caps_need_no_length() -> None:
    """Alimentari states its days, Chimica its term bands."""
    alimentari = _cumulation("alimentari-federalimentare")
    chimica = _cumulation("chimica-farmaceutica-federchimica")

    assert alimentari.fixed_term_cap(None) == alimentari.fixed_term_comporto_days
    assert chimica.fixed_term_cap(None) is None
    assert [c.scales_term for c in (_AUTOSCUOLE, chimica, alimentari)] == [
        True,
        True,
        False,
    ]


@pytest.mark.parametrize("field", ["divisor", "minimum_days"])
def test_a_part_and_a_minimum_are_at_least_one(field: str) -> None:
    """Zero is refused, one is not."""
    share = _AUTOSCUOLE.fixed_term_comporto_share
    assert share is not None
    values = share.model_dump()
    assert ContractShareComporto.model_validate(values | {field: 1})
    with pytest.raises(ValidationError):
        ContractShareComporto.model_validate(values | {field: 0})


def test_the_tiers_of_an_appointment_follow_its_paid_days() -> None:
    """Sanità: 180 paid days of an agreed 270, half of the 540 of the clause.

    Half of the 270 full-pay days are 135; the job is kept as for anyone.
    """
    sanita = _cumulation("sanita-aran")

    scaled = sanita.for_paid_period(
        200, date(2026, 1, 1), date(2026, 6, 30), contract_days=270
    )

    (band,) = scaled.bands
    assert (band.full_pay_days, band.comporto_days) == (135, 540)


def test_the_paid_days_and_the_certificate_set_the_tiers() -> None:
    """Università: 90 days worked before give 270 x 90 / 540 = 45 at full pay.

    A certificate that ends within two months of the start is paid whole for
    all the 90 days.
    """
    universita = _cumulation("universita-aran")
    start = date(2026, 1, 1)

    (long,) = universita.for_paid_period(90, start, date(2026, 6, 30)).bands
    (short,) = universita.for_paid_period(90, start, date(2026, 2, 28)).bands

    assert (long.full_pay_days, short.full_pay_days) == (45, 90)


def test_a_ccnl_without_a_paid_period_keeps_its_bands() -> None:
    """Autoscuole sets no such proportion."""
    assert _AUTOSCUOLE.for_paid_period(90, date(2026, 1, 1), date(2026, 1, 9)) is (
        _AUTOSCUOLE
    )


@pytest.mark.parametrize(
    ("dependants", "rate"),
    [(None, "0.5"), (0, "0.5"), (2, "0.5"), (3, "0.6")],
)
def test_the_reduced_rate_goes_by_the_dependants(
    dependants: int | None, rate: str
) -> None:
    """More than two of them raise it; unstated, the ordinary rate."""
    rule = SicknessCumulation(
        window_years=4,
        reduced_integration_rate=Decimal("0.5"),
        dependants_rate=DependantsRate(more_than=2, rate=Decimal("0.6")),
        bands=(
            SicknessSeniorityBand(
                seniority_months_from=0, full_pay_days=180, comporto_days=540
            ),
        ),
    )

    assert rule.reduced_rate(dependants) == Decimal(rate)
    plain = rule.model_copy(update={"dependants_rate": None})
    assert plain.reduced_rate(dependants) == Decimal("0.5")
