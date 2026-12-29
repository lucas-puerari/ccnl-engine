"""Art. 3(2), signed coordinated PDF pp. 11-12, CNEL 221747."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_a_new_complementary_hire_has_eighty_percent_of_the_table() -> None:
    """The signed 3A1 table of 2742.34 pays 2742.34 x 0.8 = 2193.87.

    This is only for a post-19-January-2012 hire assigned to the listed
    complementary activities, which the employer certifies via entry_pay.
    A standard 3A1 worker continues to earn the full 2742.34.
    """
    hired = EmploymentPeriod(date(2024, 1, 1), None)
    ordinary = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        contract_type=Permanent(),
        employment_period=hired,
    )
    complementary = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        contract_type=Permanent(entry_pay=True),
        roles=frozenset({"complementary_activity"}),
        employment_period=hired,
    )
    assert ordinary.period_gross == Decimal("2742.34")
    assert complementary.period_gross == Decimal("2193.87")
    assert ordinary.period_gross - complementary.period_gross == Decimal("548.47")


def test_a_hire_without_the_assignment_cannot_take_the_reduced_table() -> None:
    """Art. 3(2): a mere post-2012 hire cannot lose EUR 548.47 at 3A1."""
    with pytest.raises(InvalidInputError, match="needs role complementary_activity"):
        commercio_run(
            ccnl_id="bancari-abi",
            level_code="3A1",
            contract_type=Permanent(entry_pay=True),
            employment_period=EmploymentPeriod(date(2024, 1, 1)),
        )


def test_a_pre_cutoff_hire_cannot_take_the_reduced_table() -> None:
    """Art. 3(2): 19 January 2012 is excluded from the 20% reduction."""
    with pytest.raises(InvalidInputError, match="was suspended"):
        commercio_run(
            ccnl_id="bancari-abi",
            level_code="3A1",
            contract_type=Permanent(entry_pay=True),
            roles=frozenset({"complementary_activity"}),
            employment_period=EmploymentPeriod(date(2012, 1, 19)),
        )
