"""A trasferta every category has alike needs no stated category.

Legno arredamento 2026 (PDF p. 51): "30% della normale retribuzione
giornaliera" for all; the months of pay of a transfer differ by category.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.relocation.rules import relocated
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from italian_payroll_engine.working_time.travel.relocation.models import (
    RelocationMonths,
)
from tests.unit.italian_payroll_engine.variable_pay.travel.test_daily_share import _trip

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 3, 10)
_OPERAIO, _IMPIEGATO, _QUADRO = (
    WorkerCategory.OPERAIO,
    WorkerCategory.IMPIEGATO,
    WorkerCategory.QUADRO,
)


def _clause(months: str | None = None, daily: str = "40") -> CcnlTravelAllowance:
    amount = None if months is None else Decimal(months)
    return CcnlTravelAllowance.model_construct(
        long_mission_discount=Decimal(daily),
        relocation_months=None
        if amount is None
        else RelocationMonths(alone=amount, family=2 * amount),
    )


def _terms(clauses: dict[WorkerCategory, CcnlTravelAllowance]) -> TravelTerms:
    rules = _clause().model_copy(update={"by_category": clauses})
    return TravelTerms(rules, "x", hourly=cast("HourlyTerms", object()))


_ALIKE = {_OPERAIO: _clause("0.6"), _IMPIEGATO: _clause("0.5"), _QUADRO: _clause("0.5")}


def test_the_trasferta_all_have_is_paid_without_the_category() -> None:
    """Only the months of a transfer differ: the trasferta is the same."""
    terms = _terms(_ALIKE)

    assert terms.resolved(_DAY) is _ALIKE[_OPERAIO]
    assert terms.resolved(_DAY, transfer=False) is _ALIKE[_OPERAIO]


def test_a_transfer_still_asks_for_the_category() -> None:
    """17/30 or half a month: the category settles it, unless the sum is stated."""
    terms = _terms(_ALIKE)

    with pytest.raises(MissingRuleError, match="state the category"):
        terms.resolved(_DAY, transfer=True)
    with pytest.raises(MissingRuleError, match="state the category"):
        relocated(_trip(relocation=True, daily_amount=None), terms)
    stated = _trip(relocation=True, daily_amount=Decimal(60))
    assert relocated(stated, terms) is stated


@pytest.mark.parametrize(
    "clauses",
    [
        pytest.param({**_ALIKE, _QUADRO: _clause("0.5", "50")}, id="other-amount"),
        pytest.param({_IMPIEGATO: _clause(), _QUADRO: _clause()}, id="no-operaio"),
    ],
)
def test_the_category_is_asked_when_it_may_change_the_trasferta(
    clauses: dict[WorkerCategory, CcnlTravelAllowance],
) -> None:
    """Another amount, or a category with the general clause."""
    with pytest.raises(MissingRuleError, match="state the category"):
        _terms(clauses).resolved(_DAY)


def test_a_stated_category_has_its_own_entry() -> None:
    """The entry of the category, for a transfer too."""
    terms = TravelTerms(_terms(_ALIKE).rules, "x", category=_IMPIEGATO)

    assert terms.resolved(_DAY) is _ALIKE[_IMPIEGATO]
    assert terms.resolved(_DAY, transfer=True) is _ALIKE[_IMPIEGATO]
