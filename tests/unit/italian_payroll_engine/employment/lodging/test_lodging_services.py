"""The elements a service lodging keeps in a month, and the stated amounts.

Portieri A2 (art. 134 c. 3 and c. 4, art. 27 c. 5, art. 119 c. 3): the
values in kind stay in the TFR base, the cash substitutes come from the
lodging, and a stated refund of an autonomous heating is paid in proportion
to the month lived in.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.lodging.inputs import (
    LodgingHeating,
    ServiceLodging,
)
from italian_payroll_engine.employment.lodging.services import (
    _extras,
    _heated_by_substitute,
    lodged_share,
    with_lodging,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.allowance.models import LodgingElement

_A2 = {
    a.lodging or "none": a
    for a in load_ccnl("portieri-fabbricati-confedilizia")
    .level_by_code("A2")
    .fixed_allowances
}


def test_values_in_kind_stay_beside_the_other_allowances() -> None:
    """Without a stated lodging the housing value stays after the other element.

    The clause is first in the chain: it must not cut the housing value, which
    the TFR base keeps (EUR 19.34, art. 134 c. 3).
    """
    clause = _A2["none"]
    chain = MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(0),
        allowances=(
            (clause, Decimal(30)),
            (_A2["housing"], Decimal("19.34")),
            (_A2["heating_substitute"], Decimal("33.96")),
        ),
    )

    kept = with_lodging(chain, None, date(2026, 3, 1), None)

    assert [a.code for a, _ in kept.allowances] == ["CLAUSOLA_ELASTICA", "ALLOGGIO_TFR"]
    assert [amount for _, amount in kept.allowances] == [Decimal(30), Decimal("19.34")]


def test_a_lodging_taken_on_the_last_day_is_one_day_of_the_month() -> None:
    """Taken on 31 March: one day of 31 lived in the lodging, 1/31."""
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL, lodging_from=date(2026, 3, 31)
    )

    assert lodged_share(lodging, date(2026, 3, 15), None) == Decimal(1) / Decimal(31)


@pytest.mark.parametrize(("start", "days"), [(17, 4), (19, 2), (20, 1), (21, 0)])
def test_the_days_after_the_exit_are_not_days_in_the_lodging(
    start: int, days: int
) -> None:
    """Employed 10-20 March: lodging after the 20th covers none of the 11 days."""
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL, lodging_from=date(2026, 3, start)
    )
    employment = EmploymentPeriod(date(2026, 3, 10), date(2026, 3, 20))

    share = lodged_share(lodging, date(2026, 3, 1), employment)

    assert share == Decimal(days) / Decimal(11)


def test_a_central_heating_is_never_a_heating_substitute() -> None:
    """A resident with a central system: no heating substitute, whatever the month."""
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL, heating_months=frozenset({3})
    )

    assert _heated_by_substitute(lodging, date(2026, 3, 1)) is False


def test_the_energy_value_is_a_tfr_indemnity_paid_in_no_fixed_months() -> None:
    """Non-resident substitute, 40 kWh stated: the indemnity counts in the TFR.

    Its months per year are not set (``None``), unlike a refund.
    """
    lodging = ServiceLodging(
        heating=LodgingHeating.CENTRAL,
        non_resident_rooms=2,
        energy_substitute=Decimal(40),
    )

    ((energy, amount),) = _extras(lodging, Decimal(1))

    assert energy.lodging == "energy_substitute"
    assert energy.tfr_relevant is True
    assert energy.owed_without_pay is False
    assert energy.months_per_year is None
    assert amount == Decimal("40.00")


def test_the_refund_of_a_heating_is_paid_in_proportion_to_the_month() -> None:
    """A refund of 40.00 for 16 of the 31 days of March: 40 x 16/31 = 20.65.

    A refund is a monthly expense: twelve months a year, not in the TFR.
    """
    lodging = ServiceLodging(
        heating=LodgingHeating.AUTONOMOUS,
        autonomous_heating_refund=Decimal(40),
        lodging_from=date(2026, 3, 16),
    )

    ((refund, amount),) = _extras(
        lodging, lodged_share(lodging, date(2026, 3, 1), None)
    )

    assert refund.lodging == "heating_refund"
    assert refund.tfr_relevant is False
    assert refund.owed_without_pay is True
    assert refund.months_per_year == 12
    assert amount == Decimal("20.65")


@pytest.mark.parametrize(
    ("heating", "refund"),
    [
        (LodgingHeating.CENTRAL, Decimal(40)),
        (LodgingHeating.AUTONOMOUS, None),
        (LodgingHeating.AUTONOMOUS, Decimal(0)),
    ],
)
def test_heating_refund_requires_an_autonomous_system_and_a_positive_amount(
    heating: LodgingHeating, refund: Decimal | None
) -> None:
    """Art. 119 c. 3 refunds a stated cost of autonomous heating only."""
    lodging = ServiceLodging(heating=heating, autonomous_heating_refund=refund)

    assert _extras(lodging, Decimal(1)) == []


@pytest.mark.parametrize(
    ("kind", "heating", "rooms", "heating_months", "monthly", "expected"),
    [
        ("housing", LodgingHeating.CENTRAL, None, None, "19.34", "9.67"),
        ("energy", LodgingHeating.CENTRAL, None, None, "1.72", "0.86"),
        ("heating", LodgingHeating.CENTRAL, None, None, "1.72", "0.86"),
        ("heating", LodgingHeating.AUTONOMOUS, None, None, "1.72", None),
        ("probation_housing", LodgingHeating.CENTRAL, None, None, "123.31", "61.66"),
        ("probation_housing", LodgingHeating.CENTRAL, 2, None, "123.31", None),
        (
            "heating_substitute",
            LodgingHeating.SUBSTITUTE,
            None,
            frozenset({3}),
            "33.96",
            "16.98",
        ),
        (
            "heating_substitute",
            LodgingHeating.SUBSTITUTE,
            None,
            frozenset({2}),
            "33.96",
            None,
        ),
        (
            "heating_substitute",
            LodgingHeating.CENTRAL,
            2,
            frozenset({3}),
            "33.96",
            "33.96",
        ),
        ("room_substitute", LodgingHeating.CENTRAL, None, None, "11.50", None),
        ("room_substitute", LodgingHeating.CENTRAL, 2, None, "11.50", "23.00"),
    ],
)
def test_lodging_allowance_is_valued_under_its_own_rule(
    kind: LodgingElement,
    heating: LodgingHeating,
    rooms: int | None,
    heating_months: frozenset[int] | None,
    monthly: str,
    expected: str | None,
) -> None:
    """Residents occupy 10 of 20 employed days: halve amounts for those days.

    The other 10 days pay half the probation substitute (61.655 rounds to
    61.66). Non-residents take the full heating substitute in season and
    two rooms at EUR 11.50 each, not the probation substitute.
    """
    allowance = _A2[kind]
    chain = MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(0),
        allowances=((allowance, Decimal(monthly)),),
    )
    lodging = ServiceLodging(
        heating=heating,
        lodging_from=date(2026, 3, 20) if rooms is None else None,
        non_resident_rooms=rooms,
        heating_months=heating_months,
    )
    employment = EmploymentPeriod(date(2026, 3, 10), date(2026, 3, 29))

    kept = with_lodging(chain, lodging, date(2026, 3, 1), employment)

    assert kept.allowances == (
        () if expected is None else ((allowance, Decimal(expected)),)
    )


def test_chain_adds_the_refund_for_the_days_lived_in_the_lodging() -> None:
    """April 16 through 30 is half the month, so EUR 40 adds a EUR 20 refund."""
    chain = MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(0),
        allowances=((_A2["housing"], Decimal("19.34")),),
    )
    lodging = ServiceLodging(
        heating=LodgingHeating.AUTONOMOUS,
        autonomous_heating_refund=Decimal(40),
        lodging_from=date(2026, 4, 16),
    )

    kept = with_lodging(chain, lodging, date(2026, 4, 1), None)

    assert [
        (a.lodging, amount)
        for a, amount in kept.allowances
        if a.lodging == "heating_refund"
    ] == [("heating_refund", Decimal("20.00"))]
