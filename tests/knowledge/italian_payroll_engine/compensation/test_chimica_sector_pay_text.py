"""Chimica: what the Abrasivi and the GPL pay apart from the chemical sector.

Text of 19 July 2018.

- Abrasivi, gratifica feriale (PDF p. 220): "Nel corso del mese di luglio [...]
  22% del TEM", in twelfths from 1 July to 30 June, "La frazione di mese
  superiore ai 15 giorni viene considerata come mese intero".  D1 in July 2026:
  2,166.50 x 22% = 476.63; hired 10 March, four twelfths: 158.88.  Art. 42
  (p. 98) lists the TFR base "esclusivamente", without it.
- Art. 50 (pp. 132-133), the elemento perequativo without a premio: Abrasivi 19
  to 37, GPL 18 to 42, and "Per il settore Lubrificanti non trova applicazione".
- Abrasivi, art. 15 (p. 220): the EAR of 190 for the category A, none for B.
- Art. 15 B1, the EDR: the Fibre (p. 69), the Abrasivi (p. 219) and the
  Lubrificanti e GPL (p. 268) have a table of their own.  Renewal of 15 April
  2025 (PDF p. 47): the tables of the three sectors "saranno diffusi non appena
  definiti", so neither the minimi nor the EDR of July 2027 are known.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.chimica_cases import CCNL, HIRED, month
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")


@pytest.mark.parametrize(
    ("sector", "hired", "bonus"),
    [
        pytest.param("abrasivi", HIRED, "476.63", id="year"),
        pytest.param("abrasivi", date(2026, 3, 10), "158.88", id="four-twelfths"),
        pytest.param(None, HIRED, None, id="chimica"),
        pytest.param("fibre", HIRED, None, id="fibre"),
    ],
)
def test_the_gratifica_feriale_of_the_abrasivi(
    sector: str | None, hired: date, bonus: str | None
) -> None:
    """Paid in July to the Abrasivi alone."""
    items = month(7, sector=sector, hired=hired).pay_items
    paid = [i.amount for i in items if i.item_id.startswith("holiday_bonus")]

    assert paid == ([] if bonus is None else [Decimal(bonus)])


def test_the_gratifica_feriale_is_out_of_the_tfr() -> None:
    """2,166.50 / 13.5 = 160.48, less 0.50% of the base of the contributions.

    The base is in whole euros: 2,643 in July, 13.22, so 147.26; 2,167 in
    August, 10.84, so 149.64.
    """
    july, august = month(7, sector="abrasivi"), month(8, sector="abrasivi")

    assert amount(july, "tfr_2026-07-regular") == Decimal("147.26")
    assert amount(august, "tfr_2026-08-regular") == Decimal("149.64")


@pytest.mark.parametrize(
    ("level", "sector", "due"),
    [
        *(
            pytest.param(level, "abrasivi", due, id=f"abrasivi-{level}")
            for level, due in {
                "A1": 37,
                "B1": 33,
                "B2": 33,
                "C3": 31,
                "D1": 28,
                "E1": 22,
                "F": 19,
            }.items()
        ),
        *(
            pytest.param(level, "lubrificanti", due, id=f"gpl-{level}")
            for level, due in {
                "Q1": 42,
                "Q2": 38,
                "A": 34,
                "B": 32,
                "C": 28,
                "D": 27,
                "E": 24,
                "F": 22,
                "G": 21,
                "H": 20,
                "I": 18,
            }.items()
        ),
    ],
)
def test_the_elemento_perequativo_of_the_sector(
    level: str, sector: str, due: int
) -> None:
    """The gross without a premio less the gross with one."""
    options = {"oil_sector": "gpl"} if sector == "lubrificanti" else {}
    without = {"second_level_premium": False, "options": options}

    owed = month(9, level, sector, employer=without).period_gross
    assert owed - month(9, level, sector).period_gross == due


@pytest.mark.parametrize(
    ("choice", "gross", "asked"),
    [
        pytest.param("gpl", "2512.00", False, id="gpl"),
        pytest.param("lubricants", "2485.00", False, id="lubricants"),
        pytest.param(None, "2512.00", True, id="not-stated"),
    ],
)
def test_the_lubricants_have_no_elemento_perequativo(
    choice: str | None, gross: str, asked: bool
) -> None:
    """Level D, 2,485.00: a firm that does not say pays the 27 and is told."""
    options = {} if choice is None else {"oil_sector": choice}
    employer = {"second_level_premium": False, "options": options}
    result = month(9, "D", "lubrificanti", employer=employer)

    assert result.period_gross == Decimal(gross)
    assert any("oil_sector" in i.message for i in result.issues) is asked


@pytest.mark.parametrize(
    ("level", "sector", "ear"),
    [
        ("A1", "abrasivi", [190]),
        ("B1", "abrasivi", []),
        ("B2", "abrasivi", []),
        ("B1", None, [100]),
        ("Q1", "lubrificanti", [180]),
        ("Q2", "lubrificanti", [158]),
    ],
    ids=["a1", "b1", "b2", "chimica-b1", "q1", "q2"],
)
def test_the_ear_of_the_sector(level: str, sector: str | None, ear: list[int]) -> None:
    """The category B has it in the chemical sector alone."""
    items = month(9, level, sector).pay_items

    assert [i.amount for i in items if i.item_id.startswith("allowance_EAR")] == ear


def _awaited(result: PeriodResult) -> list[str]:
    return [
        b.detail
        for b in result.blockers
        if b.code == "open_limitation" and b.detail.startswith(CCNL)
    ]


def _in_2027(
    number: int, level: str, sector: str | None, contract: Permanent
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, number),
            payment_date=date(2027, number, 27),
            employment=Employment(
                ccnl_id=CCNL,
                level_code=level,
                contract_type=contract,
                employment_period=EmploymentPeriod(HIRED),
                seniority=SeniorityFact.since(HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(50), subsector=sector, second_level_premium=True
            ),
        )
    )


@pytest.mark.parametrize(
    ("level", "sector"),
    [
        ("D1", "abrasivi"),
        ("D1", "fibre"),
        ("D", "lubrificanti"),
        ("F", "lubrificanti"),
    ],
    ids=["abrasivi", "fibre", "lub-d", "lub-f"],
)
def test_no_run_is_payable_on_minimi_not_published(level: str, sector: str) -> None:
    """The minimi rise and the EDR starts in July 2027: June is paid, July is not."""
    june, july = (_in_2027(n, level, sector, Permanent()) for n in (6, 7))

    assert _awaited(june) == []
    assert _awaited(july) == [f"{CCNL}/sector_tables_july_2027"]
    assert not july.is_payable
    assert not [i for i in july.pay_items if "EDR" in i.item_id]


def test_the_chemical_sector_does_not_wait_for_them() -> None:
    """D1, July 2027: 2,480.26 and 26.00 of EDR, no table missing."""
    assert _awaited(_in_2027(7, "D1", None, Permanent())) == []
