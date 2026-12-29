"""Whether a worker is in a hire cohort, from the facts the run states."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.cohort.models import HireCohort

_WORK = load_ccnl("commercio-confcommercio").work_rules
assert _WORK is not None
_COHORTS = _WORK.hire_cohorts
_BETTING, _TRIESTE, _TRIESTE_GORIZIA = _COHORTS


def _cohort(**update: object) -> HireCohort:
    return _TRIESTE_GORIZIA.model_copy(update=update)


@pytest.mark.parametrize(
    ("hired", "subsector", "province", "held"),
    [
        (date(1999, 12, 31), "agenzie_scommesse", None, True),
        (date(2000, 1, 1), "agenzie_scommesse", None, False),
        (date(1999, 12, 31), None, None, False),
        (date(1999, 12, 31), "agenti_immobiliari", None, False),
        (None, "agenzie_scommesse", None, None),
    ],
)
def test_a_cohort_of_a_sub_sector(
    hired: date | None, subsector: str | None, province: str | None, held: object
) -> None:
    """Hired by 31 December 1999 by a betting agency."""
    assert _BETTING.holds(hired, subsector, province) is held


@pytest.mark.parametrize(
    ("hired", "province", "held"),
    [
        (date(1976, 10, 1), "IT-GO", True),
        (date(1976, 10, 2), "IT-GO", False),
        (date(1976, 10, 1), "IT-UD", False),
        (date(1976, 10, 1), None, None),
        (None, "IT-TS", None),
        (None, None, False),
        (None, "IT-UD", False),
        (date(1980, 1, 1), None, False),
    ],
)
def test_a_cohort_of_provinces(
    hired: date | None, province: str | None, held: object
) -> None:
    """In service on 1 October 1976 in Trieste or Gorizia."""
    assert _TRIESTE_GORIZIA.holds(hired, None, province) is held


def test_a_cohort_of_no_condition_holds_every_hire_by_its_day() -> None:
    """No sub-sector and no province: the hire date alone."""
    cohort = _cohort(provinces=())

    assert cohort.holds(date(1976, 10, 1), None, None) is True
    assert cohort.holds(date(1976, 10, 1), "agenzie_scommesse", "IT-RM") is True
    assert cohort.holds(None, None, None) is None


def test_the_cohorts_of_commercio() -> None:
    """The betting cohort first, then Trieste, then Trieste and Gorizia."""
    assert [(c.hired_until, c.subsectors, c.provinces) for c in _COHORTS] == [
        (date(1999, 12, 31), ("agenzie_scommesse",), ()),
        (date(1966, 9, 30), (), ("IT-TS",)),
        (date(1976, 10, 1), (), ("IT-GO", "IT-TS")),
    ]
