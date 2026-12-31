"""Direct checks of seniority count, hire cohort and promotion timing."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.element.seniority.rules import (
    _cohort_rules,
    _reprices_on_promotion,
    _seniority_count,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.seniority.cohort.apprentice.models import ApprenticeCohort
from italian_payroll_engine.seniority.definitions.models import PromotionRepricing
from tests.mutation.italian_payroll_engine.compensation.allowance.hourly import (
    test_hourly as hourly_cases,
)
from tests.mutation.italian_payroll_engine.compensation.element import (
    test_services_cadence as cadence,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL

_CUTOFF = date(2026, 1, 16)
_IMPIEGATO = WorkerCategory.IMPIEGATO
_OPERAIO = WorkerCategory.OPERAIO


def _with_increments(**changes: object) -> CCNL:
    """Use the existing change-of-cadence agreement with controlled guards.

    Returns:
        The agreement whose seniority terms include ``changes``.
    """
    rules = cadence._RULES.model_copy(update=changes)
    params = cadence._PE.parameters.model_copy(update={"seniority_increments": rules})
    return cadence._PE.model_copy(update={"parameters": params})


@pytest.mark.parametrize(
    ("months", "previous", "category", "term", "level", "expected"),
    [
        (167, 71, _IMPIEGATO, Permanent(), "4", 3),
        (168, 71, _IMPIEGATO, Permanent(), "4", 4),
        (168, None, _IMPIEGATO, Permanent(), "4", 3),
        (168, 71, _IMPIEGATO, Permanent(), "5", 2),
        (168, 71, _OPERAIO, Permanent(), "4", 0),
        (168, 71, None, FixedTerm(), "4", 0),
        (None, 71, None, Permanent(), "4", 0),
    ],
)
def test_count(
    months: int | None,
    previous: int | None,
    category: WorkerCategory | None,
    term: Permanent | FixedTerm,
    level: str,
    expected: int,
) -> None:
    """Two 36-month increments, then one per 48 months from month 72."""
    ccnl = _with_increments(
        permanent_only=True,
        excluded_categories=(_OPERAIO,),
        maximum_count_by_level={"5": 2},
    )
    if previous is None:
        count = _seniority_count(
            ccnl, ccnl.level_by_code(level), months, category, term
        )
    else:
        count = _seniority_count(
            ccnl, ccnl.level_by_code(level), months, category, term, previous
        )
    assert count == expected


@pytest.mark.parametrize(
    ("hired", "has_cohort", "amount"),
    [
        (date(2026, 1, 15), True, "11.25"),
        (_CUTOFF, True, "11.25"),
        (date(2026, 1, 17), True, "8.75"),
        (None, True, "8.75"),
        (_CUTOFF, False, "8.75"),
    ],
)
def test_apprentice_cohort(
    hired: date | None, *, has_cohort: bool, amount: str
) -> None:
    """The hire-date boundary is inclusive and must not mutate the input."""
    ordinary = hourly_cases._series("8.75")
    old = ApprenticeCohort(in_service_on=_CUTOFF, amount=hourly_cases._series("11.25"))
    ccnl = _with_increments(
        apprentice_cohort=old if has_cohort else None, apprentice_amount=ordinary
    )
    found = _cohort_rules(ccnl, hired)
    chosen = found.parameters.seniority_increments.apprentice_amount
    assert chosen is not None
    assert chosen.value_at(_CUTOFF) == Decimal(amount)
    assert (found is ccnl) is (amount == "8.75")
    assert ccnl.parameters.seniority_increments.apprentice_amount is ordinary


@pytest.mark.parametrize(
    ("next_step", "fixed", "current", "categories", "worker", "expected"),
    [
        (None, False, False, None, None, False),
        (False, False, False, None, None, False),
        (True, False, False, None, None, True),
        (False, True, False, frozenset({_IMPIEGATO}), _IMPIEGATO, True),
        (False, True, False, frozenset({_IMPIEGATO}), _OPERAIO, False),
        (False, False, True, None, None, True),
        (False, False, True, frozenset({_IMPIEGATO}), _IMPIEGATO, True),
        (False, False, True, frozenset({_IMPIEGATO}), None, False),
    ],
)
def test_promotion_repricing(
    next_step: bool | None,
    *,
    fixed: bool,
    current: bool,
    categories: frozenset[WorkerCategory] | None,
    worker: WorkerCategory | None,
    expected: bool,
) -> None:
    """Both special pricing methods respect the category restriction."""
    change = cadence._RULES.cadence_change
    assert change is not None
    promotion = (
        None
        if next_step is None
        else PromotionRepricing(
            at_next_increment=next_step,
            kept_fixed=fixed,
            at_current_rate=current,
            categories=categories,
            provenance=change.provenance,
        )
    )
    assert (
        _reprices_on_promotion(_with_increments(on_promotion=promotion), worker)
        is expected
    )
