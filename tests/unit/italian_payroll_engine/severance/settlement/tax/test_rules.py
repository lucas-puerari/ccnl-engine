"""The deduction of D.M. 20 March 2008 on the separate tax of the TFR."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, Permanent
from italian_payroll_engine.severance.loaders import load_tfr_settlement_rules
from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
from italian_payroll_engine.severance.settlement.fund.services import _Fund
from italian_payroll_engine.severance.settlement.gap.models import (
    _ADVANCES,
    _BEFORE_2001,
    _NO_RULES,
)
from italian_payroll_engine.severance.settlement.models import TfrCessationDeduction
from italian_payroll_engine.severance.settlement.tax.rules import (
    _rate_gap,
    _tax_gap,
    _trunc4,
    average_rate,
    cessation_deduction,
    separate_tax,
    untaxed,
    with_advances,
)
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.types import Bracket
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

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


def test_the_lower_threshold_uses_the_configured_full_deduction() -> None:
    """At the lower limit, use 75, not the next band's 50 + 20."""
    rule = TfrCessationDeduction(
        full=Decimal(75),
        floor=Decimal(50),
        span=Decimal(20),
        lower=Decimal(7500),
        middle=Decimal(28000),
        upper=Decimal(30000),
    )
    rules = _RULES.model_copy(update={"cessation_deduction": rule})
    assert cessation_deduction(rules, Decimal(7500)) == Decimal("75.00")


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
    assert inputs["average_rate"] == Decimal("0.23")
    assert inputs["brackets_year"] == "2026"


def test_separate_tax_subtracts_the_recorded_fixed_term_deduction() -> None:
    """€1,000 for one year gives a €12,000 reference taxed at 23% on either scale."""
    period = EmploymentPeriod(date(2025, 2, 1), date(2026, 1, 28))
    ctx = settlement_context(period=period, contract_type=FixedTerm())
    fund = _Fund(Decimal(1000), Decimal(0), Decimal(0))
    inputs: dict[str, Decimal | str] = {}

    # Art. 19 c. 1-ter TUIR: 61.97 for 12 months. The cessation deduction is
    # 50 + 20 * trunc4(16,000 / 20,500) = 65.608, rounded to 65.61.
    expected_tax = Decimal(230) - Decimal("61.97") - Decimal("65.61")
    assert separate_tax((ctx, _RULES, 12), fund, Decimal(1000), None, inputs) == (
        expected_tax
    )
    assert inputs["fixed_term_deduction"] == Decimal("61.97")


@pytest.mark.parametrize(
    ("advanced", "withheld"), [(Decimal(100), Decimal(0)), (Decimal(0), Decimal(23))]
)
def test_separate_tax_records_advances_even_if_one_amount_is_zero(
    advanced: Decimal, withheld: Decimal
) -> None:
    """Either a taxable advance or prior withholding belongs in the record."""
    ctx = settlement_context()
    fund = _Fund(Decimal(1000), Decimal(0), Decimal(100), advanced, withheld)
    inputs: dict[str, Decimal | str] = {}

    separate_tax((ctx, _RULES, 73), fund, Decimal(1000), None, inputs)

    assert inputs["advances_taxable"] == advanced
    assert inputs["advances_tax"] == withheld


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


@pytest.mark.parametrize(
    ("taxable", "tax", "complete"),
    [
        (None, None, False),
        (Decimal(80), None, False),
        (None, Decimal(18), False),
        (Decimal(80), Decimal(0), True),
    ],
)
def test_the_rate_requires_both_tax_facts_for_prior_advances(
    taxable: Decimal | None, tax: Decimal | None, complete: bool
) -> None:
    """The tax and its base must both be known, but may be zero."""
    ctx = settlement_context()
    fund = _Fund(Decimal(1000), Decimal(0), Decimal(100), taxable, tax)

    assert _rate_gap(ctx, fund) is (None if complete else _ADVANCES)


@pytest.mark.parametrize(
    ("taxable", "tax", "missing"),
    [
        (None, Decimal(0), True),
        (Decimal(80), None, True),
        (Decimal(80), Decimal(0), False),
    ],
)
def test_an_advance_is_untaxed_if_either_tax_fact_is_missing(
    taxable: Decimal | None, tax: Decimal | None, missing: bool
) -> None:
    """A known zero is not a missing value in the settlement conguaglio."""
    advance = TfrAdvancePaid(date(2026, 1, 20), Decimal(100), taxable, tax)

    assert untaxed((advance,)) is missing


def test_current_year_advances_add_to_prior_tax_facts() -> None:
    """Add taxable bases (80 + 45 + 15) and withholding (18 + 10 + 3)."""
    fund = _Fund(Decimal(1000), Decimal(0), Decimal(100), Decimal(80), Decimal(18))
    advances = (
        TfrAdvancePaid(date(2026, 1, 5), Decimal(50), Decimal(45), Decimal(10)),
        TfrAdvancePaid(date(2026, 1, 20), Decimal(20), Decimal(15), Decimal(3)),
    )

    result = with_advances(fund, advances)

    assert result.advances_taxable == Decimal(140)
    assert result.advances_tax == Decimal(31)
