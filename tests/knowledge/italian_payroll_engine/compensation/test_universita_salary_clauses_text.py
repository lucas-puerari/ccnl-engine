"""University salary clauses, signed 2008, 2024 and 2026 texts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("universita-aran")


def test_ep_additional_assignment_paid_at_locally_bargained_share() -> None:
    """2008 art. 75(9), p. 53: 50%-66% of available net fee.

    If the local net fee is EUR 200 and local bargaining chooses 60%, the
    university awards EUR 120 as accessory pay, above position and results pay.
    """
    ordinary = march_run(
        "universita-aran", "ELEVATA_PROFESSIONALITA", WorkerCategory.IMPIEGATO
    )
    assigned = march_run(
        "universita-aran",
        "ELEVATA_PROFESSIONALITA",
        WorkerCategory.IMPIEGATO,
        BonusEvent(date(2026, 3, 10), Decimal("120.00")),
    )
    assert assigned.period_gross - ordinary.period_gross == Decimal("120.00")


@pytest.mark.parametrize("mode", ["agile_work", "remote_work"])
def test_agile_and_remote_work_keep_the_same_table_salary(mode: str) -> None:
    """2024 arts. 11(4) p. 23 and 16(3) p. 27: unchanged office pay.

    2026 table B2 p. 22 gives a EUR 26,694.39 annual Funzionari rate
    for twelve months, plus the thirteenth: 26,694.39 / 12 = 2,224.53.
    The caller's work-mode role does not reduce contractual salary.
    """
    office = march_run("universita-aran", "FUNZIONARIO", WorkerCategory.IMPIEGATO)
    distance = march_run(
        "universita-aran",
        "FUNZIONARIO",
        WorkerCategory.IMPIEGATO,
        roles=frozenset({mode}),
    )
    assert distance.period_gross == office.period_gross
    assert [
        item.amount for item in distance.pay_items if item.kind == "base_salary_earning"
    ] == [Decimal("2224.53")]


def test_cel_receives_the_current_linguistic_expert_salary() -> None:
    """2008 art. 68 p. 50 is superseded by 2026 table B2 p. 22.

    CEL 2026 annual EUR 18,985.52 over twelve months = EUR 1,582.1266...;
    table B1 p. 18 specifies monthly increments: 2024 EUR 1,511.69
    plus 2025 EUR 35.22 and 2026 EUR 35.22 = EUR 1,582.13.
    """
    result = march_run("universita-aran", "CEL", WorkerCategory.IMPIEGATO)
    assert [
        item.amount for item in result.pay_items if item.kind == "base_salary_earning"
    ] == [Decimal("1582.13")]


@pytest.mark.parametrize(
    ("year", "monthly"),
    [(2024, "1511.69"), (2025, "1546.91"), (2026, "1582.13"), (2027, "1618.59")],
)
def test_cel_supported_salary_tables(year: int, monthly: str) -> None:
    """December 2025 B2 p. 54 and July 2026 B2 p. 22: annual rates over 12."""
    level = load_ccnl("universita-aran").level_by_code("CEL")
    assert level.base_salary.value_at(date(year, 1, 1)) == Decimal(monthly)


def test_cel_retained_supplement_is_not_absorbed_again() -> None:
    """CEL sequence Art. 2, pp. 4-5: EUR 100 - EUR 87.71 = EUR 12.29."""
    supplement = IndividualElement(
        "cel_university_supplement", Decimal("12.29"), absorbable=False
    )
    result = march_run(
        "universita-aran", "CEL", WorkerCategory.IMPIEGATO, elements=(supplement,)
    )
    assert [
        item.amount
        for item in result.pay_items
        if "cel_university_supplement" in item.item_id
    ] == [Decimal("12.29")]


def test_promotion_preserves_caller_stated_personal_difference() -> None:
    """2008 art. 78(7), p. 55: keep the personal difference.

    Caller reports the previous EUR 2,008.31 wage. 2026 table B2 p. 22:
    Collaboratori EUR 23,399.88 / 12 = 1,949.99; difference EUR 58.32.
    The caller retains the personal amount until another vertical promotion;
    an ordinary renewal alone does not absorb the protected difference.
    """
    element = IndividualElement(
        "promotion_difference",
        Decimal("58.32"),
        absorbable=False,
    )
    result = march_run(
        "universita-aran",
        "COLLABORATORE",
        WorkerCategory.IMPIEGATO,
        elements=(element,),
    )
    assert [
        item.amount
        for item in result.pay_items
        if "promotion_difference" in item.item_id
    ] == [Decimal("58.32")]
    assert [
        item.amount for item in result.pay_items if item.kind == "base_salary_earning"
    ] == [Decimal("1949.99")]
