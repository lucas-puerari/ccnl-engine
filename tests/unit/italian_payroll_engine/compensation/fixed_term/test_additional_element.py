"""The elemento aggiuntivo of the OTD, art. 54-bis (verbale 28/05/2026, p. 34).

From 1 January 2027 an OTD with three consecutive years of 150 days with the
employer is paid 0.4% of the salario contrattuale on the hours.  Area2,
100 hours: before 2027 or with two years nothing; with three, 0.4% of the
same base the terzo elemento is paid on.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.base.rules import percentage_due
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import (
    FixedTerm,
    Permanent,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.hourly.models import HourlyPercentage


def _element() -> HourlyPercentage:
    rule = load_ccnl("operai-agricoli-florovivaisti").parameters.fixed_term_pay
    assert rule is not None
    (element,) = (p for p in rule.hourly_pay.percentages if p.fixed_term_years)
    return element


@pytest.mark.parametrize(
    ("contract", "due"),
    [
        (FixedTerm(qualifying_years=3), True),
        (FixedTerm(qualifying_years=2), False),
        (Permanent(), False),
    ],
    ids=["three-years", "two-years", "permanent"],
)
def test_the_element_needs_three_years(
    contract: FixedTerm | Permanent, due: bool
) -> None:
    """Three consecutive years of 150 days, from 1 January 2027.

    The rate is 0 from 2022 to 2026 and the series starts in 2022: before
    either, nothing is due.
    """
    element = _element()
    assert percentage_due(element, contract, date(2027, 3, 1), None) is due
    assert not percentage_due(element, contract, date(2026, 12, 31), None)
    assert not percentage_due(element, contract, date(2021, 1, 1), None)


def test_unknown_years_are_a_missing_fact() -> None:
    """In force and not stated: the run cannot tell whether it is due."""
    with pytest.raises(MissingRequiredFactError, match="qualifying_years"):
        percentage_due(_element(), FixedTerm(), date(2027, 3, 1), None)
