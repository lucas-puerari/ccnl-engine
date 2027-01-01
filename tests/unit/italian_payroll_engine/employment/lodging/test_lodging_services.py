"""The elements a service lodging keeps in a month, and the stated amounts.

Portieri A2 (art. 134 c. 3 and c. 4, art. 27 c. 5, art. 119 c. 3): the
values in kind stay in the TFR base, the cash substitutes come from the
lodging, and a stated refund of an autonomous heating is paid in proportion
to the month lived in.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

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
        allowances=((clause, Decimal(30)), (_A2["housing"], Decimal("19.34"))),
    )

    kept = with_lodging(chain, None, date(2026, 3, 1), None)

    assert [a.code for a, _ in kept.allowances] == ["CLAUSOLA_ELASTICA", "ALLOGGIO_TFR"]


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
    """Employed from 10 to 20 March: lodging after the 20th accounts for none of 11 days."""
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
    assert refund.months_per_year == 12
    assert amount == Decimal("20.65")
