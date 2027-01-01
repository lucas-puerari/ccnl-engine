"""Unit tests for the art. 12 TUIR deduction arithmetic of family rules."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.family.inputs import Dependent, DependentRelationship
from italian_payroll_engine.family.rules import prorate

_D = Decimal
_CHILD = DependentRelationship.CHILD
_ALL_MONTHS = frozenset(range(1, 13))


def _child(allocation_pct: Decimal | None) -> Dependent:
    """Return a child with every condition stated but the given share.

    Returns:
        The child, over the whole tax year.
    """
    return Dependent(
        _CHILD,
        birth_date=date(2015, 1, 1),
        own_income=_D(0),
        allocation_pct=allocation_pct,
        residency_eligibility=True,
        dependent_from=None,
        dependent_until=None,
    )


def test_prorate_grants_nothing_while_a_fact_is_missing_in_due_months() -> None:
    """A child of unknown share may qualify in every month: no deduction yet (c. 3).

    The unknown share is named and the amount is zero, not the 100 per cent
    that would be applied to a stated whole share.
    """
    deduction = prorate(_child(None), _ALL_MONTHS, _D(1000))
    assert deduction.amount == _D(0)
    assert deduction.missing_facts == ("allocation_pct",)


def test_prorate_names_no_missing_fact_when_no_month_is_due() -> None:
    """Without due months there is nothing the unknown fact could grant."""
    deduction = prorate(_child(None), frozenset(), _D(1000))
    assert deduction.amount == _D(0)
    assert deduction.missing_facts == ()


def test_prorate_computes_months_and_share_of_a_stated_child() -> None:
    """1,000 a year, six months, 50 per cent: 1000 x 6 / 12 x 50 / 100 = 250."""
    deduction = prorate(_child(_D(50)), frozenset(range(1, 7)), _D(1000))
    assert deduction.amount == _D(250)
    assert deduction.missing_facts == ()
