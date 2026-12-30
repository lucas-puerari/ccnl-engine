"""Steps of level whose months go by the category of the worker."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.step.rules import (
    category_step,
    category_undecided,
    chain_entry,
    hired_within_wait,
    months_on_level,
)
from italian_payroll_engine.compensation.entry.transition.rules import (
    transitioned_level,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice, Permanent

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_CRAFTS = "metalmeccanico-artigianato"
_START = date(2024, 11, 16)


@pytest.mark.parametrize(
    ("category", "wait"),
    [
        (WorkerCategory.IMPIEGATO, 12),
        (WorkerCategory.OPERAIO, 24),
        (None, 24),
    ],
)
def test_the_wait_is_that_of_the_category(
    category: WorkerCategory | None, wait: int
) -> None:
    """An unknown category takes the longest wait; the other levels stay."""
    ccnl = load_ccnl(_CRAFTS)
    stepped = category_step(ccnl, category, Permanent())
    sixth = stepped.level_by_code("6")
    assert (sixth.transition_to, sixth.transition_after_months) == ("5", wait)
    assert chain_entry(stepped, sixth)
    assert stepped.levels[1:] == ccnl.levels[1:]


@pytest.mark.parametrize(
    ("category", "contract"),
    [
        (WorkerCategory.QUADRO, Permanent()),
        (WorkerCategory.OPERAIO, Apprentice(months_elapsed=30)),
    ],
    ids=["category-not-named", "apprentice"],
)
def test_who_has_no_step_stays_at_the_level(
    category: WorkerCategory, contract: Permanent | Apprentice
) -> None:
    """A category the clause does not name and an apprentice do not pass."""
    stepped = category_step(load_ccnl(_CRAFTS), category, contract)
    sixth = stepped.level_by_code("6")
    assert sixth.transition_to is None
    assert not category_undecided(sixth, _START, date(2026, 1, 1))
    paid = transitioned_level(stepped, sixth, contract, date(2030, 1, 1), _START)
    assert paid.code == "6"


def test_a_ccnl_without_such_a_step_is_the_same_one() -> None:
    """Nothing is copied where no level steps by category."""
    ccnl = load_ccnl("logistica-trasporto-confetra-viaggiante")
    assert category_step(ccnl, WorkerCategory.OPERAIO, Permanent()) is ccnl


@pytest.mark.parametrize(
    ("as_of", "months", "undecided"),
    [
        (date(2025, 10, 1), 11, False),
        (date(2025, 11, 1), 12, True),
        (date(2026, 10, 1), 23, True),
        (date(2026, 11, 1), 24, False),
    ],
)
def test_the_month_of_the_passage_counts_as_completed(
    as_of: date, months: int, *, undecided: bool
) -> None:
    """Months completed on the 16th count for the whole of that month."""
    sixth = category_step(load_ccnl(_CRAFTS), None, Permanent()).level_by_code("6")
    assert months_on_level(sixth, _START, as_of) == months
    assert category_undecided(sixth, _START, as_of) is undecided
    assert hired_within_wait(sixth, _START, as_of) is (months < 24)
    assert not category_undecided(sixth, None, as_of)


@pytest.mark.parametrize("named", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
def test_a_clause_of_one_category_waits_for_the_category(named: WorkerCategory) -> None:
    """A dental operaio passes after ten months, an impiegato never does."""
    ccnl = load_ccnl(_CRAFTS)
    sixth = ccnl.level_by_code("6").model_copy(
        update={"transition_category_months": {named: 10}}
    )
    ccnl = ccnl.model_copy(update={"levels": (sixth, *ccnl.levels[1:])})
    unknown = category_step(ccnl, None, Permanent()).level_by_code("6")
    assert unknown is sixth
    assert chain_entry(ccnl, unknown)
    assert transitioned_level(ccnl, unknown, None, date(2030, 1, 1), _START) is unknown
    assert not category_undecided(unknown, _START, date(2025, 8, 1))
    assert category_undecided(unknown, _START, date(2025, 9, 1))
    assert category_undecided(unknown, _START, date(2030, 1, 1))
    stated = category_step(ccnl, named, Permanent()).level_by_code("6")
    assert stated.transition_after_months == 10


def test_a_level_some_other_steps_to_opens_no_chain() -> None:
    """The fifth is reached from the sixth, and steps to nothing."""
    ccnl = load_ccnl(_CRAFTS)
    assert not chain_entry(ccnl, ccnl.level_by_code("5"))
    assert not chain_entry(ccnl, ccnl.level_by_code("4"))


def test_other_steps_count_from_the_first_of_the_month() -> None:
    """A rider of 16 January has completed five months in July, not six."""
    rider = load_ccnl("logistica-trasporto-confetra-viaggiante").level_by_code("L110")
    assert months_on_level(rider, date(2026, 1, 16), date(2026, 7, 1)) == 5
