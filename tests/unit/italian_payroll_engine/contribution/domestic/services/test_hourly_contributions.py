"""The hourly INPS contributions of a domestic worker, as the breakdown states them.

INPS Circ. 9/2026 par. 2, employee and employer share of one hour:

- up to 24 weekly hours, effective hourly pay up to 9.61: 0.43 and 1.27,
  1.39 for the employer of a fixed-term worker;
- over 24 weekly hours: 0.31 and 0.93.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.contribution.domestic.services import (
    compute_domestic_breakdown,
)
from italian_payroll_engine.employment.inputs import Contract, FixedTerm, Permanent
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.sector.loaders import load_year_rules

_RULES = load_year_rules(2026, TaxSector.LAVORO_DOMESTICO, 1)
_HOURS = Decimal(100)


@pytest.mark.parametrize(
    ("weekly", "contract", "employee", "employer"),
    [
        pytest.param("20", Permanent(), "0.43", "1.27", id="short-week"),
        pytest.param("20", FixedTerm(), "0.43", "1.39", id="fixed-term"),
        pytest.param("40", Permanent(), "0.31", "0.93", id="long-week"),
    ],
)
def test_each_share_is_its_rate_for_the_hours(
    weekly: str, contract: Contract, employee: str, employer: str
) -> None:
    """100 hours: each share and its component are 100 times the hourly rate."""
    paid = compute_domestic_breakdown(
        _RULES, Decimal(weekly), _HOURS, Decimal(8), contract
    )

    assert (paid.employee, paid.employer) == (
        Decimal(employee) * 100,
        Decimal(employer) * 100,
    )
    assert [(c.name, c.base, c.rate, c.amount) for c in paid.components] == [
        ("domestic_employee_per_hour", _HOURS, Decimal(employee), paid.employee),
        ("domestic_employer_per_hour", _HOURS, Decimal(employer), paid.employer),
    ]


@pytest.mark.parametrize(
    ("weekly", "hours", "message"),
    [
        pytest.param(
            None,
            _HOURS,
            "domestic CCNL requires Employment.weekly_hours "
            "to select the INPS contribution bracket",
            id="weekly-hours",
        ),
        pytest.param(
            Decimal(20),
            None,
            "domestic CCNL requires PeriodFacts.contributable_hours "
            "to compute INPS contributions",
            id="contributable-hours",
        ),
    ],
)
def test_a_missing_fact_is_named(
    weekly: Decimal | None, hours: Decimal | None, message: str
) -> None:
    """The error tells the caller which field to state and why."""
    with pytest.raises(MissingRequiredFactError) as error:
        compute_domestic_breakdown(_RULES, weekly, hours, Decimal(8), Permanent())

    assert str(error.value) == message
    assert error.value.feature == "domestic_contributions"
