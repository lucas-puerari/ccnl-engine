"""The Vetro tables B, B-bis, C and D, levels of their sub-sector.

Signed tables of 9 April 2026 (FILCTEM, pp. 3-4), "Minimi al 01/01/2026":
Tabella "C" "1 100 1.166,10**", "* Più € 10,33 a titolo di EDR", "** Più
€ 5,28 di superminimo"; Tabella "D" "L 100 1.125,88", "A 214,9 2.389,31".
Tables of 2023-2025 (p. 5): Tabella "B" "1 100 [...] 1.093,72** [...]
1.128,79**" from 01/01/2024 and 01/04/2025, Tabella "B-bis" the same
amounts from 01/04/2024 and 01/07/2025.  Tabella "A" stays the table of a
run that states no sub-sector: "F 1 100 1.683,88".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.support import regular_period

_VETRO = "vetro-meccanizzato-assovetro"


def _items(level_code: str, subsector: str | None) -> dict[str, Decimal]:
    result = regular_period(
        ccnl_id=_VETRO,
        level_code=level_code,
        month=6,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
    )
    items: dict[str, Decimal] = {}
    for item in result.pay_items:
        if item.kind == "base_salary_earning":
            items["base"] = item.amount
        elif item.kind == "fixed_allowance_earning":
            items[item.allowance_code] = item.amount
    return items


@pytest.mark.census("vetro-meccanizzato-assovetro")
@pytest.mark.parametrize(
    ("level_code", "subsector", "base"),
    [
        ("SO_1", "soffio", "1166.10"),
        ("SO_9A", "soffio", "2412.41"),
        ("LD_L", "lampade_display", "1125.88"),
        ("LD_A", "lampade_display", "2389.31"),
        ("TR_5A", "trasformazione", "1772.54"),
        ("F", None, "1683.88"),
        ("F", "soffio", "1683.88"),
    ],
)
def test_the_minimum_of_the_subsector_table(
    level_code: str, subsector: str | None, base: str
) -> None:
    """June 2026: the minimum of the level on the table of its sub-sector."""
    assert _items(level_code, subsector)["base"] == Decimal(base)


@pytest.mark.parametrize(
    ("subsector", "month", "base"),
    [
        ("trasformazione", 5, "1128.79"),
        ("trasformazione_vetro_piano", 5, "1093.72"),
        ("trasformazione_vetro_piano", 7, "1128.79"),
    ],
)
def test_the_b_bis_tranches(subsector: str, month: int, base: str) -> None:
    """2025: Tabella B-bis reaches the amounts of Tabella B three months later."""
    ccnl, _ = with_subsector(load_ccnl(_VETRO), subsector, None)
    level = ccnl.level_by_code("TR_1")
    assert level.base_salary.value_at(date(2025, month, 1)) == Decimal(base)


def test_the_level_1_of_soffio_carries_edr_and_superminimo() -> None:
    """June 2026: level 1 of Tabella C adds the EDR and a superminimo of 5,28."""
    items = _items("SO_1", "soffio")
    assert items["TER"] == Decimal("10.33")
    assert items["SUPERMINIMO_L1"] == Decimal("5.28")


def test_lampade_has_no_edr() -> None:
    """Tabella D prints no EDR note."""
    assert "TER" not in _items("LD_L", "lampade_display")


@pytest.mark.parametrize(
    ("level_code", "subsector", "field"),
    [
        ("SO_1", None, "EmployerProfile.subsector"),
        ("SO_1", "lampade_display", "Employment.level_code"),
        ("LD_L", "trasformazione", "Employment.level_code"),
    ],
)
def test_a_subsector_level_needs_its_subsector(
    level_code: str, subsector: str | None, field: str
) -> None:
    """A level of another sub-sector, or with none stated, is refused."""
    with pytest.raises(InvalidInputError) as exc:
        _items(level_code, subsector)
    assert exc.value.field == field


@pytest.mark.parametrize(
    ("level_code", "subsector", "increment"),
    [
        ("TR_5A", "trasformazione", "14.98"),
        ("TR_6A", "trasformazione", "16.53"),
        ("TR_8A", "trasformazione", "17.56"),
        ("SO_8A", "soffio", "17.56"),
        ("SO_9A", "soffio", "17.56"),
    ],
)
def test_an_a_level_takes_the_increment_of_the_next_row(
    level_code: str, subsector: str, increment: str
) -> None:
    """Art. 35 has no A row: the next row up, the top row as cap (worker-favourable)."""
    result = regular_period(
        employment=Employment(
            ccnl_id=_VETRO,
            level_code=level_code,
            seniority=SeniorityFact(
                months=30,
                as_of=date(2026, 1, 1),
                source=SenioritySource.EMPLOYER_RECORDS,
            ),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        month=6,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
    )
    (item,) = [i for i in result.pay_items if i.kind == "seniority_earning"]
    assert item.amount == Decimal(increment)
