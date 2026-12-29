"""Edilizia artigianato art. 77 (testo integrale of 20 May 2025, PDF p. 102).

"5° Impiegati di 2ª operai 5° livello; [...] 1° Impiegati di 4ª primo impiego
e operai comuni": levels 1 to 5 hold operai and impiegati, with the minimi in
common and the rest by category.

Hired in January 2018, March 2026:

- the impiegato of level 3 is paid by the month, with four biennial scatti of
  10.78: 1,426.72 + 517.85 + 10.33 + 43.12 = 1,998.02;
- dismissed on 31 March, the impiegato of level 5 has two months of notice
  (art. 72), the month counting thirteenth and fourteenth: (1,646.04 + 522.91
  + 10.33 + 50.20) x 14 / 12 x 2 = 5,202.12;
- the operaio of level 5 has ten working days (art. 33), from 1 to 13 April,
  without scatti and extra months: 2,179.28 x 10 / 26 = 838.18.

Level 6 is of the impiegati alone (p. 103: "Appartengono a questo livello gli
impiegati sia tecnici che amministrativi con funzioni direttive").
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    dismissed,
    march_run,
    notice_paid,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_CCNL = "edilizia-artigianato-cna"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def test_the_impiegato_of_level_3_is_paid_by_the_month() -> None:
    """The minimo of the level and the scatti, which the operai do not have."""
    assert march_run(_CCNL, "3", _I).period_gross == Decimal("1998.02")


@pytest.mark.parametrize(
    ("category", "amount"),
    [(_O, "838.18"), (_I, "5202.12")],
    ids=["operaio", "impiegato"],
)
def test_the_notice_of_each_category(category: WorkerCategory, amount: str) -> None:
    """Ten working days or two months at level 5."""
    assert notice_paid(dismissed(_CCNL, "5", category)) == [Decimal(amount)]


@pytest.mark.parametrize("level", ["1", "2", "3", "4", "5"])
def test_a_category_not_stated_is_asked_for(level: str) -> None:
    """No notice is computed and the issues name the category."""
    result = dismissed(_CCNL, level, None)

    assert notice_paid(result) == []
    _assert_not_payable(result)


def test_level_6_has_no_operai() -> None:
    """An operaio is refused, an impiegato needs no category."""
    with pytest.raises(InvalidInputError, match="category"):
        march_run(_CCNL, "6", _O)
    issues = march_run(_CCNL, "6", None).issues
    assert "category" not in {i.fact for i in issues}


def test_the_apprentice_without_a_category_is_not_payable() -> None:
    """The INPS rate of the apprentices is one: the pay asks for the category."""
    track = Apprentice(14, track="gruppo_2_operai")

    _assert_not_payable(march_run(_CCNL, "3", None, contract=track))


def _assert_not_payable(result: PeriodResult) -> None:
    (issue,) = (i for i in result.issues if i.fact == "category")
    assert issue.code == "pay_category_unknown"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert not result.is_net_pay_payable
    assert not result.is_employer_cost_complete
