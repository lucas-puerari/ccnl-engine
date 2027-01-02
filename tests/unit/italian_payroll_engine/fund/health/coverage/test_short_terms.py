"""The element of a fund for the fixed terms too short for the fund."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.fund.health.coverage.rules import (
    covers_worker,
    owes_element_alone,
)
from italian_payroll_engine.fund.health.models import ContractualFund

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_DAY = date(2026, 3, 1)
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_ONE = {"periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "20"}]}
_SOURCE = {"status": "assumed", "location": None, "note": "test"}
_DATA: dict[str, object] = {
    "code": "health",
    "description": "health",
    "employer": {"monthly": _ONE},
    "alternative": {"monthly": _ONE},
    "minimum_fixed_term_months": 9,
    "alternative_short_terms": _SOURCE,
    "provenance": _SOURCE,
}


def _fund(**fields: object) -> ContractualFund:
    return ContractualFund.model_validate({**_DATA, **fields})


def _request(
    *,
    ends: date | None = date(2026, 6, 30),
    contract: object = None,
    funds: frozenset[str] | None = frozenset(),
) -> PeriodCalculationRequest:
    period = SimpleNamespace(
        started_on=date(2026, 1, 1), ended_on=ends, probation_until=None
    )
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            employer=SimpleNamespace(subsector=None, contractual_funds=funds),
            contract_type=contract or FixedTerm(),
            weekly_hours=None,
            employment_period=period,
        ),
    )


@pytest.mark.parametrize(
    ("funds", "owed"),
    [
        (frozenset(), True),
        (frozenset({"other"}), True),
        (None, True),
        (frozenset({"health"}), False),
    ],
    ids=["none", "another", "unstated", "paid"],
)
def test_a_short_term_has_the_element_of_an_unpaid_fund(
    funds: frozenset[str] | None, owed: bool
) -> None:
    """Six months against nine: never the fund, the element if it is not paid."""
    request = _request(funds=funds)

    assert not covers_worker(_fund(), request, _O, "3", _DAY)
    assert owes_element_alone(_fund(), request, _O, "3", _DAY) is owed


@pytest.mark.parametrize(
    "request_",
    [_request(ends=date(2026, 9, 30)), _request(contract=Permanent())],
    ids=["nine-months", "permanent"],
)
def test_a_worker_of_the_fund_is_not_one_of_the_element_alone(
    request_: PeriodCalculationRequest,
) -> None:
    """The fund, and its element when unpaid, already covers them."""
    assert covers_worker(_fund(), request_, _O, "3", _DAY)
    assert not owes_element_alone(_fund(), request_, _O, "3", _DAY)


@pytest.mark.parametrize(
    "fields",
    [
        {"alternative_short_terms": None},
        {"categories": [_I]},
        {"levels": ["4"]},
        {"provinces": ["MI"]},
    ],
    ids=["element-of-the-covered", "category", "level", "scope"],
)
def test_the_other_limits_of_the_fund_stay(fields: dict[str, object]) -> None:
    """Only the length of the term is set aside."""
    request = _request()
    request.__dict__["work_province"] = None
    assert not owes_element_alone(_fund(**fields), request, _O, "3", _DAY)


@pytest.mark.parametrize(
    ("category", "level", "probation_until", "owed"),
    [
        (_O, "3", date(2026, 2, 28), True),
        (_I, "3", date(2026, 2, 28), False),
        (_O, "4", date(2026, 2, 28), False),
        (_O, "3", date(2026, 3, 1), False),
    ],
    ids=["all-met", "other-category", "other-level", "in-probation"],
)
def test_the_category_the_level_and_the_day_decide_together(
    category: WorkerCategory, level: str, probation_until: date, *, owed: bool
) -> None:
    """A fund of the operai of level 3 after the prova."""
    fund = _fund(categories=[_O], levels=["3"], excludes_probation=True)
    request = _request()
    request.employment_period.__dict__["probation_until"] = probation_until
    assert owes_element_alone(fund, request, category, level, _DAY) is owed


@pytest.mark.parametrize(
    ("day", "owed"),
    [(date(2026, 3, 1), True), (date(2025, 3, 1), False)],
    ids=["six-months-of-2026", "the-whole-2025"],
)
def test_the_year_of_the_run_counts_the_months_of_the_term(
    day: date, *, owed: bool
) -> None:
    """January 2025 to June 2026: short of nine months in the second year only."""
    fund = _fund(fixed_term_months_in_year=True)
    request = _request()
    request.employment_period.__dict__["started_on"] = date(2025, 1, 1)
    assert owes_element_alone(fund, request, _O, "3", day) is owed


@pytest.mark.parametrize(
    "fields",
    [{"alternative": None}, {"alternative_in_pay": True}],
    ids=["no-element", "element-in-the-pay"],
)
def test_the_clause_needs_an_element_of_its_own(fields: dict[str, object]) -> None:
    """There is nothing else to pay to the short terms."""
    with pytest.raises(
        ValueError,
        match="health: alternative_short_terms needs an alternative of its own",
    ):
        _fund(**fields)
