"""The maternity top-up by category: who has it, and what is asked."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from ccnl_engine.absence.insured.maternity.rules import (
    MATERNITY_CATEGORY_UNKNOWN,
    top_up_of_category,
)
from ccnl_engine.absence.insured.maternity_rules import MaternityRules
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationStatus
from ccnl_engine.employment.category.models import WorkerCategory

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.models import InsuredAbsenceRules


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
    assert top_up_of_category(treatment, category) == (treatment.maternity, ())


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
        rules, asked = top_up_of_category(treatment, category)
        assert rules is not None
        assert rules.net_basis
        assert MaternityRules.model_validate(
            rules.model_dump() | {"integration_categories": ()}
        ) == MaternityRules(net_basis=True, provenance=rules.provenance)
        assert len(asked) == (category is None)


def test_the_unknown_category_is_named() -> None:
    """A missing fact that leaves the run incomplete."""
    issue = top_up_of_category(_treatment(), None)[1][0]
    assert issue.code == MATERNITY_CATEGORY_UNKNOWN
    assert issue.capability == "maternity_leave"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "category"
    assert issue.message == (
        "the CCNL tops up the maternity leave of some categories of workers, and "
        "neither the level nor the request gives the category: the leave is paid "
        "without the top-up; state Employment.category"
    )


def test_a_clause_for_everybody_asks_nothing() -> None:
    """No categories, no clause and no treatment."""
    treatment = _treatment(integration_categories=())
    assert top_up_of_category(treatment, None) == (treatment.maternity, ())
    bare = treatment.model_copy(update={"maternity": None})
    assert top_up_of_category(bare, None) == (None, ())
    assert top_up_of_category(None, None) == (None, ())


def test_categories_need_a_top_up() -> None:
    """Without a rate there is nothing to keep to a category."""
    with pytest.raises(ValidationError, match="maternity top-up require its rate"):
        _treatment(integration_rate=None, integration_months=None)
