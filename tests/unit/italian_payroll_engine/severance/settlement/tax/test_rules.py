"""The deduction of D.M. 20 March 2008 on the separate tax of the TFR."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, Permanent
from italian_payroll_engine.severance.loaders import load_tfr_settlement_rules
from italian_payroll_engine.severance.settlement.fund.services import _Fund
from italian_payroll_engine.severance.settlement.gap.models import (
    _BEFORE_2001,
    _NO_RULES,
)
from italian_payroll_engine.severance.settlement.tax.rules import (
    _rate_gap,
    _tax_gap,
    _trunc4,
    average_rate,
    cessation_deduction,
    separate_tax,
)
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.types import Bracket

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_LOADED = load_tfr_settlement_rules(2026)
assert _LOADED is not None
_RULES = _LOADED


@pytest.mark.parametrize(
    ("reference", "deduction"),
    [
        (Decimal(0), Decimal(0)),
        (Decimal(1), Decimal("70.00")),
        (Decimal(7500), Decimal("70.00")),
        # 50 + 20 * trunc4(20,499.99 / 20,500) = 50 + 20 * 0.9999
        (Decimal("7500.01"), Decimal("70.00")),
        # 50 + 20 * trunc4(10,250 / 20,500) = 60
        (Decimal(17750), Decimal("60.00")),
        (Decimal(28000), Decimal("50.00")),
        # 50 * trunc4(1,000 / 2,000) = 25
        (Decimal(29000), Decimal("25.00")),
        # 50 * trunc4(1 / 2,000) = 50 * 0.0005 = 0.025, half up
        (Decimal(29999), Decimal("0.03")),
        (Decimal(30000), Decimal(0)),
        (Decimal(45000), Decimal(0)),
    ],
)
def test_the_deduction_follows_the_reference_income(
    reference: Decimal, deduction: Decimal
) -> None:
    """70 up to 7,500, down to 50 at 28,000, down to zero at 30,000."""
    assert cessation_deduction(_RULES, reference) == deduction


def test_the_shares_take_four_decimals() -> None:
    """20,500 - 1 over 20,500 is 0.99995..., taken as 0.9999: 69.998, 70.00."""
    assert cessation_deduction(_RULES, Decimal(7501)) == Decimal("70.00")
    # 50 + 20 * trunc4(20,000 / 20,500) = 50 + 20 * 0.9756 = 69.512
    assert cessation_deduction(_RULES, Decimal(8000)) == Decimal("69.51")


def test_a_year_without_the_rule_deducts_nothing() -> None:
    """The deduction is a rule of the year: none stated, none due."""
    rules = _RULES.model_copy(update={"cessation_deduction": None})
    assert cessation_deduction(rules, Decimal(1000)) == Decimal(0)


@pytest.mark.parametrize("year", [2026, 2027])
def test_historical_top_bracket_includes_solidarity(year: int) -> None:
    """At 110,000, the historical scale gives 5,980 + 2,475 + 25,935 + 4,300."""
    rules = load_tfr_settlement_rules(year)
    assert rules is not None
    brackets = (
        Bracket(Decimal(28000), Decimal("0.23")),
        Bracket(Decimal(50000), Decimal("0.33")),
        Bracket(None, Decimal("0.43")),
    )
    reference, rate, scale = average_rate(Decimal(110000), 144, brackets, rules)
    assert (reference, rate, scale) == (
        Decimal(110000),
        Decimal(38690) / Decimal(110000),
        "2006",
    )


def test_a_year_without_rules_leaves_the_tax_open() -> None:
    """No months of service are counted without rules, unless a rate is stated."""
    ctx = cast("RunContext", None)
    fund = _Fund(Decimal(0), Decimal(0), Decimal(0))
    day = date(2028, 1, 31)
    assert _tax_gap(ctx, fund, None, TerminationTFREvent(day), ()) is _NO_RULES
    stated = TerminationTFREvent(day, separate_tax_rate=Decimal("0.23"))
    assert _tax_gap(ctx, fund, None, stated, ()) is None


def test_separate_tax_records_the_cessation_deduction_it_applies() -> None:
    """€1,000 for 12 years gives €1,000 reference income; €230 less €70."""
    brackets = (Bracket(None, Decimal("0.23")),)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(contract_type=Permanent()),
            contract=SimpleNamespace(
                year_rules=SimpleNamespace(irpef_brackets=brackets)
            ),
        ),
    )
    inputs: dict[str, Decimal | str] = {}
    fund = _Fund(Decimal(1000), Decimal(0), Decimal(0))

    assert separate_tax(
        (ctx, _RULES, 144), fund, Decimal(1000), None, inputs
    ) == Decimal(160)
    assert inputs["cessation_deduction"] == Decimal(70)


def test_share_is_truncated_not_rounded_to_four_digits() -> None:
    """A fifth decimal of nine still leaves 0.1234."""
    assert _trunc4(Decimal("0.12349")) == Decimal("0.1234")


@pytest.mark.parametrize(
    ("hired", "in_scope"), [(date(2000, 12, 31), False), (date(2001, 1, 1), True)]
)
def test_rate_can_be_computed_for_a_hire_on_the_first_day_of_the_new_regime(
    hired: date, in_scope: bool
) -> None:
    """The last hire of 2000 is excluded; the first of 2001 is not."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(employment_period=EmploymentPeriod(hired))
        ),
    )
    assert _rate_gap(ctx, _Fund(Decimal(1000), Decimal(0), Decimal(0))) is (
        None if in_scope else _BEFORE_2001
    )
