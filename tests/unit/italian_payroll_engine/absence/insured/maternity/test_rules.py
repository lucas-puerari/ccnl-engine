"""The maternity top-up by category: who has it, and what is asked."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.maternity.models import (
    MaternityRateChange,
    MaternityRules,
)
from italian_payroll_engine.absence.insured.maternity.rules import (
    MATERNITY_CATEGORY_UNKNOWN,
    top_up_of_category,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules

_LEAVE = date(2026, 2, 1)


def _treatment(**changes: object) -> InsuredAbsenceRules:
    work = load_ccnl("multiservizi-anip").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.maternity is not None
    maternity = MaternityRules.model_validate(
        work.insured_absence.maternity.model_dump() | changes
    )
    return work.insured_absence.model_copy(update={"maternity": maternity})


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO])
def test_a_category_of_the_clause_has_its_rules(category: WorkerCategory) -> None:
    """The rules themselves, with nothing to ask."""
    treatment = _treatment()
    assert top_up_of_category(treatment, category, _LEAVE, _LEAVE) == (
        treatment.maternity,
        (),
    )


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, None])
def test_the_others_have_no_top_up_of_the_leave(
    category: WorkerCategory | None,
) -> None:
    """No rate and no length, whatever the clause has; the rest stays."""
    lengths: tuple[dict[str, object], ...] = (
        {"next_integration_rate": "0.5", "next_integration_days": 30},
        {"integration_months": None, "integration_days": 120},
        {"integration_months": None, "integration_whole_leave": True},
    )
    for length in lengths:
        treatment = _treatment(net_basis=True, **length)
        rules, asked = top_up_of_category(treatment, category, _LEAVE, _LEAVE)
        assert rules is not None
        assert rules.net_basis
        assert MaternityRules.model_validate(
            rules.model_dump() | {"integration_categories": ()}
        ) == MaternityRules(net_basis=True, provenance=rules.provenance)
        assert len(asked) == (category is None)


def test_the_unknown_category_is_named() -> None:
    """A missing fact that leaves the run incomplete."""
    issue = top_up_of_category(_treatment(), None, _LEAVE, _LEAVE)[1][0]
    assert issue.code == MATERNITY_CATEGORY_UNKNOWN
    assert issue.capability == "maternity_leave"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "category"
    assert issue.message == (
        "the CCNL tops up the maternity leave of some categories of workers, and "
        "neither the level nor the request gives the category: the leave is paid "
        "without the top-up; state Employment.category"
    )


@pytest.mark.parametrize(
    ("paid_from", "changes", "asked"),
    [
        (date(2026, 5, 31), {}, 1),
        (date(2026, 6, 1), {}, 0),
        (date(2026, 6, 1), {"extra_months_withheld": True}, 1),
        (
            date(2026, 6, 1),
            {"next_integration_rate": "0.5", "next_integration_months": 1},
            1,
        ),
    ],
)
def test_past_the_top_up_the_category_is_not_asked(
    paid_from: date, changes: dict[str, object], asked: int
) -> None:
    """Four months from 1 February end on 31 May 2026, without a second period."""
    _, issues = top_up_of_category(_treatment(**changes), None, _LEAVE, paid_from)
    assert len(issues) == asked


def test_a_clause_for_everybody_asks_nothing() -> None:
    """No categories, no clause and no treatment."""
    treatment = _treatment(integration_categories=())
    assert top_up_of_category(treatment, None, _LEAVE, _LEAVE) == (
        treatment.maternity,
        (),
    )
    bare = treatment.model_copy(update={"maternity": None})
    assert top_up_of_category(bare, None, _LEAVE, _LEAVE) == (None, ())
    assert top_up_of_category(None, None, _LEAVE, _LEAVE) == (None, ())


def test_categories_need_a_top_up() -> None:
    """Without a rate there is nothing to keep to a category."""
    with pytest.raises(ValidationError, match="maternity top-up require its rate"):
        _treatment(integration_rate=None, integration_months=None)


def _limited(**changes: object) -> InsuredAbsenceRules:
    limit: dict[str, object] = {
        "integration_categories": (),
        "longest_absence_after_birth": 7,
    }
    return _treatment(**(limit | changes))


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, None])
def test_a_long_absence_after_the_birth_leaves_the_law_alone(
    category: WorkerCategory | None,
) -> None:
    """Tessile-moda artigianato art. 65: no rate, length or limit; nothing asked."""
    treatment = _limited(net_basis=True)
    rules, asked = top_up_of_category(
        treatment, category, _LEAVE, _LEAVE, long_absence=True
    )
    assert rules is not None
    assert asked == ()
    assert rules == MaternityRules(
        net_basis=True, holiday=rules.holiday, provenance=rules.provenance
    )


def test_a_rise_of_the_target_does_not_bring_the_top_up_back() -> None:
    """Past the limit no day is topped up, before or after a change of the rate."""
    change = date(2026, 3, 1)
    source = _limited().maternity
    assert source is not None
    treatment = _limited(
        integration_rate_changes=(
            MaternityRateChange(
                valid_from=change, rate=Decimal(1), provenance=source.provenance
            ),
        )
    )
    rules, _ = top_up_of_category(treatment, None, _LEAVE, _LEAVE, long_absence=True)
    assert rules is not None
    assert [rules.rate_on(day) for day in (_LEAVE, change)] == [None, None]


@pytest.mark.parametrize("long_absence", [False, None])
def test_an_absence_within_the_limit_keeps_the_top_up(
    *, long_absence: bool | None
) -> None:
    """The same rules when it is not longer, and when nothing is said."""
    treatment = _limited()
    assert top_up_of_category(
        treatment, None, _LEAVE, _LEAVE, long_absence=long_absence
    ) == (treatment.maternity, ())


def test_a_ccnl_without_a_limit_ignores_the_absence() -> None:
    """Its top-up is due however long the worker stays away."""
    treatment = _treatment()
    found = top_up_of_category(
        treatment, WorkerCategory.IMPIEGATO, _LEAVE, _LEAVE, long_absence=True
    )
    assert found == (treatment.maternity, ())


def test_no_treatment_has_no_rules() -> None:
    """A CCNL without insured absences, or without the maternity among them."""
    bare = _treatment().model_copy(update={"maternity": None})
    for treatment in (None, bare):
        assert top_up_of_category(
            treatment, None, _LEAVE, _LEAVE, long_absence=True
        ) == (None, ())


def test_the_limit_needs_a_top_up() -> None:
    """One month is a limit, none is not, and neither stands without a rate."""
    assert _limited(longest_absence_after_birth=1).maternity is not None
    with pytest.raises(ValidationError, match="greater than or equal to 1"):
        _limited(longest_absence_after_birth=0)
    message = "the longest absence of a maternity top-up requires its rate"
    with pytest.raises(ValidationError, match=message):
        _limited(integration_rate=None)
