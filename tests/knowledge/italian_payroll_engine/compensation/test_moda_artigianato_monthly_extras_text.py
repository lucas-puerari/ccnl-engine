"""Area Tessile/Moda, Chimica/Ceramica artigianato: the funds and the cash allowance.

Signed text of 16 July 2024 (PDF a42631366ff4):

- art. 23 (pp. 23-24): 11.65 a month on twelve for the bilateralità, or 30.00 on
  thirteen to the worker of a firm that does not pay it, "escluso il TFR", by the
  hours of a part-timer and the percentage of an apprentice;
- art. 24 (p. 25): 10.42 to SAN.ARTI., or 25.00 on thirteen; a fixed term of less than
  12 months is not enrolled;
- arts. 86 and 114 (pp. 114, 131): 6% of the minimo to who handles money, every worker
  of the Area Chimica/Ceramica, the impiegati alone of the Area Tessile/Moda.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")
_BOTH = frozenset({"ebna", "sanarti"})
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _pay(
    kind: str = "regular",
    month: int = 3,
    *,
    funds: frozenset[str] = _BOTH,
    subsector: str | None = None,
    **employment: object,
) -> PeriodResult:
    return run(
        kind,
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        employment={"category": _OPERAIO, "roles": frozenset(), **employment},
        employer={"subsector": subsector, "contractual_funds": funds},
    )


@pytest.mark.parametrize("subsector", [None, "occhialeria", "chimica"])
def test_the_firm_pays_the_two_funds(subsector: str | None) -> None:
    """11.65 and 10.42 a month, of the firm alone; outside both, 55.00 more pay."""
    result = _pay(subsector=subsector)
    paid = {
        i.item_id.partition("_")[0]: i.amount
        for i in result.pay_items
        if i.item_id.endswith("_er")
    }
    assert paid == {"ebna": Decimal("11.65"), "sanarti": Decimal("10.42")}
    outside = _pay(subsector=subsector, funds=frozenset())
    assert outside.period_gross - result.period_gross == 55


def test_the_solidarity_contribution_on_the_ebna_share() -> None:
    """EBNA page, artisan firms: 43.84 (art. 23 p. 24) / 12 x 10%, 0.37 a month."""
    (item,) = (
        i for i in _pay().pay_items if i.item_id == "ebna_2026-03-regular_solidarity"
    )
    assert item.amount == Decimal("0.37")


@pytest.mark.parametrize(
    ("funds", "extra"),
    [({"sanarti"}, "30.00"), ({"ebna"}, "25.00"), (set(), "55.00")],
)
def test_the_element_of_a_firm_outside_the_funds(funds: set[str], extra: str) -> None:
    """In the month and in the thirteenth."""
    for kind, month in (("regular", 3), ("thirteenth", 12)):
        whole = _pay(kind, month).period_gross
        other = _pay(kind, month, funds=frozenset(funds)).period_gross
        assert other - whole == Decimal(extra)


def test_the_element_follows_the_hours_of_a_part_timer() -> None:
    """Twenty hours of forty: 15.00 and 12.50."""
    half: dict[str, Any] = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }
    extra = _pay(funds=frozenset(), **half).period_gross - _pay(**half).period_gross
    assert extra == Decimal("27.50")


@pytest.mark.parametrize(
    ("end", "first_end", "extra"),
    [
        (date(2026, 7, 31), None, 30),  # eleven months
        (date(2026, 8, 31), None, 55),  # twelve
        (date(2026, 12, 31), date(2026, 7, 31), 30),  # eleven, then extended
    ],
)
def test_a_short_fixed_term_is_not_enrolled(
    end: date, first_end: date | None, extra: int
) -> None:
    """Hired on 1 September 2025: under 12 months the 30.00 of the EBNA alone."""
    term: dict[str, Any] = {
        "contract_type": FixedTerm(term_ends_on=end, first_term_ends_on=first_end),
        "employment_period": EmploymentPeriod(date(2025, 9, 1), end),
    }
    outside = _pay(funds=frozenset(), **term).period_gross
    assert outside - _pay(**term).period_gross == extra


@pytest.mark.parametrize(
    ("subsector", "level", "category", "paid"),
    [
        (None, "4", _IMPIEGATO, "97.08"),  # 1,617.92
        (None, "4", _OPERAIO, "0"),
        ("occhialeria", "4", _IMPIEGATO, "100.42"),  # 1,673.65
        ("chimica", "3", _OPERAIO, "98.97"),  # 1,649.46
        ("vetro", "3", _IMPIEGATO, "98.97"),
        ("ceramica", "D", _OPERAIO, "97.30"),  # 1,621.73
    ],
)
def test_who_handles_money(
    subsector: str | None, level: str, category: WorkerCategory, paid: str
) -> None:
    """Six per cent of the minimo with the role maneggio_denaro."""
    facts: dict[str, Any] = {
        "subsector": subsector,
        "level_code": level,
        "category": category,
    }
    role = frozenset({"maneggio_denaro"})
    extra = _pay(roles=role, **facts).period_gross - _pay(**facts).period_gross
    assert extra == Decimal(paid)
