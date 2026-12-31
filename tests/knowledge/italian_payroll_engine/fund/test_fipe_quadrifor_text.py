"""Quadrifor for the quadri of the Pubblici esercizi.

CCNL of 8 February 2018, art. 155 (PDF pp. 114-115): "(2) Il contributo annuo
a favore di Quadrifor è pari a euro 75,00, di cui euro 50,00 a carico
dell'azienda ed euro 25,00 a carico del Quadro. (3) La decorrenza della
contribuzione di cui al comma precedente sarà stabilita dalle parti".  No
convention was found, so the fund is posted only when the employer names it.

A quadro A, June 2026: a twelfth a month, 50 / 12 = 4.17 and 25 / 12 = 2.08.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.fund.health.default.policies import ON_STATEMENT
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNL = "pubblici-esercizi-fipe-angem"


def _june(funds: frozenset[str] | None, level: str = "Qa") -> PeriodResult:
    return regular_period(
        ccnl_id=_CCNL,
        level_code=level,
        month=6,
        employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
    )


def _posted(result: PeriodResult) -> list[Decimal]:
    return sorted(
        i.amount for i in result.pay_items if i.item_id.startswith("quadrifor")
    )


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_twelfth_of_each_share_when_named() -> None:
    """2.08 from the quadro and 4.17 from the firm."""
    result = _june(frozenset({"quadrifor"}))

    assert _posted(result) == [Decimal("2.08"), Decimal("4.17")]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_firm_that_does_not_name_it_posts_nothing() -> None:
    """C. 3: no start date is known."""
    assert _posted(_june(frozenset())) == []


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(("level", "told"), [("Qa", True), ("4", False)])
def test_unstated_funds_name_it_to_a_quadro_alone(level: str, *, told: bool) -> None:
    """Nothing posted; a notice that does not block names Quadrifor."""
    result = _june(None, level)

    assert _posted(result) == []
    notices = [i for i in result.issues if i.code == ON_STATEMENT]
    assert [("quadrifor" in i.message, i.blocks) for i in notices] == (
        [(True, False)] if told else []
    )
