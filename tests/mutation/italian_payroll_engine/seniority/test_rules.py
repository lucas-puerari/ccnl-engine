"""Boundary cases for seniority increment eligibility, counts and amounts."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    _seniority_amount,
    increments_apply,
)
from tests.mutation.italian_payroll_engine.seniority.rules import (
    test_seniority_applicability as applicability,
)
from tests.mutation.italian_payroll_engine.seniority.rules.test_seniority import (
    _tiered_increments,
)


@pytest.mark.parametrize("count", [None, 0], ids=["unspecified", "explicit-zero"])
def test_no_steps_without_a_positive_count_or_service_months(count: int | None) -> None:
    """Without service months, an unspecified or zero count earns no steps."""
    assert _resolve_seniority_count(applicability._rules(), "L1", count, None) == 0


def test_explicit_count_can_equal_the_maximum() -> None:
    """The limit is inclusive: a worker may claim all three available steps."""
    rules = applicability._rules(maximum_count=3)
    assert _resolve_seniority_count(rules, "L1", 3, None) == 3


def test_level_maximum_of_zero_disables_increments() -> None:
    """A zero level maximum blocks payment even with a rate and a global cap."""
    rules = applicability._rules(maximum_count_by_level={"L1": 0})
    assert not increments_apply(rules, "L1", None, apprentice=False)


def test_zero_steps_do_not_require_a_rate_in_force() -> None:
    """No steps are payable before the fixture's rate starts in January 2020."""
    assert _seniority_amount(
        applicability._rules(),
        "L1",
        count=0,
        as_of=date(2019, 12, 1),
        worker_category=None,
        is_apprentice=False,
        seniority_months=0,
    ) == Decimal(0)


def test_tiered_pricing_prefers_service_months_to_the_count() -> None:
    """At 120 months, 3 x 24 plus 48 buys three EUR 10 steps and one EUR 15 step."""
    assert _seniority_amount(
        _tiered_increments(),
        "L1",
        count=3,
        as_of=date(2026, 6, 1),
        worker_category=None,
        is_apprentice=False,
        seniority_months=120,
    ) == Decimal("45.00")


@pytest.mark.parametrize(
    "category", [None, WorkerCategory.OPERAIO], ids=["level", "category"]
)
def test_maturation_prices_the_step_at_the_applicable_first_cadence(
    category: WorkerCategory | None,
) -> None:
    """At 48 months, a 36-month first step matured in June 2025, at EUR 20.

    Without the applicable override, the earlier 24-month threshold would
    price that step in June 2024 at EUR 10 instead.
    """
    rules = applicability._rules(
        priced_at_maturation=True,
        first_cadence_months_by_level={"L1": 36} if category is None else {},
        first_cadence_months_by_category={"operaio": 36} if category else {},
        amount_by_level={
            "L1": {
                "periods": [
                    {
                        "valid_from": "2020-01-01",
                        "valid_until": "2025-01-01",
                        "value": "10.00",
                    },
                    {
                        "valid_from": "2025-01-01",
                        "valid_until": None,
                        "value": "20.00",
                    },
                ]
            }
        },
    )
    assert _seniority_amount(
        rules,
        "L1",
        count=1,
        as_of=date(2026, 6, 1),
        worker_category=category,
        is_apprentice=False,
        seniority_months=48,
    ) == Decimal("20.00")


def test_over_limit_count_error_identifies_seniority_and_offers_remediation() -> None:
    """The structured error identifies the rejected feature and how to fix it."""
    rules = applicability._rules(maximum_count=3)
    with pytest.raises(InvalidInputError) as error:
        _resolve_seniority_count(rules, "L1", 4, None)
    assert error.value.feature == "seniority"
    assert error.value.remediation
