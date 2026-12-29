"""Building cooperatives and building PMI: the month and its percentages, on the texts.

Cooperatives: CCNL of 24 May 2004 (CNEL 657) with the renewals to 21 February 2025
(CNEL 212523).  PMI: text of Confapi Aniem of 15 April 2025 (FILLEA print), PDF pages.

- Minimi: coop Allegato 10 of 2025 (p. 31), PMI Allegato B (p. 188).  An hour is the
  month over 173 (coop arts. 51 and 80; PMI arts. 11 and 45).
- March 2026, operaio of level 3: coop 1,445.31 + 519.54 = 1,964.85, PMI 1,414.38 +
  520.00 = 1,934.38.  4.95% in cash (coop art. 46 bis, PMI art. 5), 18.5% due and
  14.2% at the Cassa (coop art. 58, PMI art. 18); a holiday adds eight hours, 9.5 on
  the 48-hour week of the PMI (art. 17, p. 42).
- 4 November: eight hours by themselves, outside the percentages (coop art. 57, PMI
  art. 17): 66.84 + 24.02 and 65.40 + 24.05.
- EVR, mensa, trasporto and the rest are in no list of the percentages; the ITS is:
  86.50 with 4.28 and 16.00.
- Scatti of the impiegati (coop art. 83, PMI art. 49), five at most.  The article of
  the coops prints no amount for level 1.
- 13th and premio annuo of the impiegati (coop arts. 96-97, PMI arts. 63-64).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    IndividualElement,
    SecondLevelAgreement,
    SecondLevelElement,
)
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_COOP, _PMI = "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)
_BOTH = pytest.mark.parametrize("ccnl", [_COOP, _PMI], ids=["coop", "pmi"])
_COOP_DAYS = (date(2025, 2, 1), date(2026, 3, 1), date(2027, 3, 1))
_PMI_DAYS = (date(2025, 4, 1), date(2026, 3, 1), date(2027, 3, 1))


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("level", "minimi", "contingenza"),
    [
        ("8", ("2712.99", "2837.99", "2962.99"), "544.46"),
        ("7", ("2274.90", "2379.90", "2484.90"), "537.48"),
        ("6", ("1953.34", "2043.34", "2133.34"), "530.98"),
        ("5", ("1659.16", "1735.66", "1812.16"), "525.21"),
        ("4", ("1485.49", "1553.74", "1621.99"), "521.70"),
        ("3", ("1381.81", "1445.31", "1508.81"), "519.54"),
        ("2", ("1240.72", "1297.72", "1354.72"), "516.63"),
        ("1", ("1085.21", "1135.21", "1185.21"), "513.73"),
    ],
)
def test_the_table_of_the_cooperatives(
    level: str, minimi: tuple[str, ...], contingenza: str
) -> None:
    """The three dates of Allegato 10; the quadri on the levels 7 and 8."""
    ccnl = load_ccnl(_COOP)
    for code in (level, f"{level}Q") if level in {"7", "8"} else (level,):
        found = ccnl.level_by_code(code)
        values = tuple(str(found.base_salary.value_at(day)) for day in _COOP_DAYS)
        assert values == minimi
    paid = _items(building_payslip(f"{_COOP} {level} impiegato"))
    assert paid["base_salary"] == Decimal(minimi[1])
    assert paid["allowance_CONTINGENZA"] == Decimal(contingenza)
    assert paid["allowance_EDR"] == Decimal("10.33")


@pytest.mark.parametrize(
    ("level", "minimi", "contingenza"),
    [
        ("7", ("2175.96", "2175.96", "2325.96"), "535.12"),
        ("6", ("1958.36", "1958.36", "2093.36"), "530.79"),
        ("5", ("1631.98", "1631.98", "1744.48"), "524.31"),
        ("4", ("1523.17", "1523.17", "1628.17"), "522.15"),
        ("3", ("1414.38", "1414.38", "1511.88"), "520.00"),
        ("2", ("1272.94", "1272.94", "1360.69"), "517.16"),
        ("1", ("1087.99", "1087.99", "1162.99"), "513.46"),
    ],
)
def test_the_table_of_the_pmi(
    level: str, minimi: tuple[str, ...], contingenza: str
) -> None:
    """The two tranches of Allegato B, April 2025 and March 2027."""
    found = load_ccnl(_PMI).level_by_code(level)
    values = tuple(str(found.base_salary.value_at(day)) for day in _PMI_DAYS)
    assert values == minimi
    paid = _items(building_payslip(f"{_PMI} {level} impiegato"))
    assert paid["base_salary"] == Decimal(minimi[1])
    assert paid["allowance_CONTINGENZA"] == Decimal(contingenza)
    assert paid["allowance_EDR"] == Decimal("10.33")


@pytest.mark.parametrize(
    ("ccnl", "holidays", "riposi", "gross", "net"),
    [
        (_COOP, None, "97.26", "363.50", "279.01"),
        (_COOP, 1, "101.76", "380.31", "291.91"),
        (_PMI, None, "95.75", "357.86", "274.68"),
        (_PMI, 1, "100.18", "374.41", "287.38"),
    ],
    ids=["coop", "coop_holiday", "pmi", "pmi_holiday"],
)
def test_the_percentages_of_the_month(
    ccnl: str, holidays: int | None, riposi: str, gross: str, net: str
) -> None:
    """4.95% paid, 18.5% due and 14.2% at the Cassa on 173 hours."""
    result = building_payslip(f"{ccnl} 3 operaio", hours=173, holidays=holidays)
    paid = _items(result)
    assert paid["riposi_annui"] == Decimal(riposi)
    assert paid["cassa_edile"] == Decimal(gross)
    assert paid["cassa_edile_accrual"] == Decimal(net)


@pytest.mark.parametrize(
    ("ccnl", "holiday", "worked"),
    [(_COOP, 40, 8), (_COOP, 48, 8), (_PMI, 40, 8), (_PMI, 48, None)],
    ids=["coop_40", "coop_48", "pmi_40", "pmi_48"],
)
def test_the_hours_of_a_holiday(ccnl: str, holiday: int, worked: int | None) -> None:
    """A holiday is worth eight hours of work; 9.5 for the PMI on 48 hours."""
    who = f"{ccnl} 3 operaio"
    if worked is None:
        paid = _items(
            building_payslip(who, hours=160, holidays=2, weekly=48, full_week=48)
        )
        # 1,934.38 / 173 x (160 + 19) x 4.95%, the hour kept at a 173rd or a 208th
        plain = _items(building_payslip(who, hours=179, weekly=48, full_week=48))
        assert paid["riposi_annui"] == plain["riposi_annui"]
        return
    one = building_payslip(
        who, hours=160, holidays=1, weekly=holiday, full_week=holiday
    )
    more = building_payslip(who, hours=160 + worked, weekly=holiday, full_week=holiday)
    assert one.period_gross == more.period_gross


@pytest.mark.parametrize(
    ("ccnl", "amount"), [(_COOP, "90.86"), (_PMI, "89.45")], ids=["coop", "pmi"]
)
def test_the_fourth_of_november_is_paid_apart(ccnl: str, amount: str) -> None:
    """Eight hours, and the percentages of the month as in October."""
    who = f"{ccnl} 3 operaio"
    november = _items(building_payslip(who, 11, hours=168))
    october = _items(building_payslip(who, 10, hours=168))
    assert november["former_holiday"] == Decimal(amount)
    assert "former_holiday" not in october
    for code in ("riposi_annui", "cassa_edile", "cassa_edile_accrual"):
        assert november[code] == october[code]


@_BOTH
def test_the_cassa_pays_the_gratifica(ccnl: str) -> None:
    """The firm owes an operaio no thirteenth month."""
    with pytest.raises(InvalidInputError, match="grants no thirteenth"):
        building_payslip(
            f"{ccnl} 3 operaio", 12, run=PayrollRun.thirteenth(2026, 12), hours=173
        )


@_BOTH
def test_the_end_pays_an_operaio_no_leave(ccnl: str) -> None:
    """The percentages have paid ferie and permits already."""
    ended = building_payslip(f"{ccnl} 3 operaio", hours=80, ended=date(2026, 3, 13))
    assert not [i for i in ended.pay_items if i.item_id.startswith("leave_")]


@_BOTH
@pytest.mark.parametrize(
    ("code", "added"),
    [
        ("evr", "86.50"),
        ("mensa", "86.50"),
        ("trasporto", "86.50"),
        ("reperibilita", "86.50"),
        ("attrezzi", "86.50"),
        ("guida_pulmini", "86.50"),
        ("its", "106.78"),
    ],
)
def test_the_amounts_of_the_place(ccnl: str, code: str, added: str) -> None:
    """Paid alone, but the ITS: 86.50 with 4.95% and 18.5% of it."""
    element = SecondLevelElement(
        code=code,
        monthly=Decimal("86.50"),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=date(2025, 1, 1),
        extra_months=False,
        tfr_relevant=False,
    )
    who = f"{ccnl} 3 operaio"
    paid = building_payslip(who, hours=173, elements=(element,))
    plain = building_payslip(who, hours=173)
    assert paid.period_gross - plain.period_gross == Decimal(added)


@pytest.mark.parametrize(
    ("worker", "amount"),
    [
        (f"{_COOP} 8 impiegato", "82.65"),
        (f"{_COOP} 7 impiegato", "69.70"),
        (f"{_COOP} 6 impiegato", "64.25"),
        (f"{_COOP} 5 impiegato", "52.30"),
        (f"{_COOP} 4 impiegato", "48.10"),
        (f"{_COOP} 3 impiegato", "44.95"),
        (f"{_COOP} 2 impiegato", "41.10"),
        (f"{_COOP} 1 impiegato", None),
        (f"{_COOP} 3 operaio", None),
        (f"{_PMI} 7 impiegato", "69.70"),
        (f"{_PMI} 6 impiegato", "64.20"),
        (f"{_PMI} 5 impiegato", "52.30"),
        (f"{_PMI} 4 impiegato", "48.05"),
        (f"{_PMI} 3 impiegato", "44.95"),
        (f"{_PMI} 1 impiegato", "41.10"),
        (f"{_PMI} 3 operaio", None),
    ],
)
def test_five_scatti_after_eleven_years(worker: str, amount: str | None) -> None:
    """The article is of the impiegati alone; no amount, no scatto."""
    hours = 173 if worker.endswith("operaio") else None
    paid = _items(building_payslip(worker, hours=hours, hired=date(2015, 1, 1)))
    assert paid.get("seniority") == (None if amount is None else Decimal(amount))


@pytest.mark.parametrize(
    ("ccnl", "month", "ten_twelfths"),
    [(_COOP, "2271.20", "1892.67"), (_PMI, "2166.62", "1805.52")],
    ids=["coop", "pmi"],
)
def test_the_two_extra_months(ccnl: str, month: str, ten_twelfths: str) -> None:
    """The month whole in December; hired in September, ten twelfths in June."""
    who = f"{ccnl} 5 impiegato"
    thirteenth = building_payslip(who, 12, run=PayrollRun.thirteenth(2026, 12))
    premio = building_payslip(
        who, 6, run=PayrollRun.fourteenth(2026, 6), hired=date(2025, 9, 1)
    )
    assert thirteenth.period_gross == Decimal(month)
    assert premio.period_gross == Decimal(ten_twelfths)


@pytest.mark.parametrize(
    ("worker", "code", "pay"),
    [
        (f"{_COOP} 5 impiegato cash_handler_with_error_liability", "CASH", "180.87"),
        (f"{_COOP} 5 impiegato lavori_galleria", "GALLERIA", "25.82"),
        (f"{_COOP} 1 impiegato cash_handler_with_error_liability", "CASH", "131.92"),
        (f"{_COOP} 1 impiegato lavori_galleria", "GALLERIA", "25.82"),
        (f"{_COOP} 7Q quadro", "INDENNITA_FUNZIONE", "170.00"),
        (f"{_PMI} 5 impiegato cash_handler_with_error_liability", "CASH", "172.50"),
        (f"{_PMI} 5 impiegato lavori_galleria", "GALLERIA", "25.82"),
        (f"{_PMI} 5 impiegato direttivo_senza_limitazione_orario", "DIR", "539.07"),
        (f"{_PMI} 5 impiegato laureato_tecnico_amministrativo", "LAUREATO", "81.60"),
        (f"{_PMI} 3 impiegato diplomato_tecnico_amministrativo", "DIPLO", "113.15"),
        (f"{_PMI} 3 operaio caposquadra", "CAPOSQUADRA", "193.44"),
        (f"{_PMI} 3 operaio caposquadra_armamento_piu_gruppi", "CAPO", "270.81"),
    ],
)
def test_the_allowance_of_the_role(worker: str, code: str, pay: str) -> None:
    """8%, 25%, 5%, 8%, 10% and 14%, or the euro of the article."""
    hours = 173 if "operaio" in worker else None
    paid = _items(building_payslip(worker, hours=hours))
    found = [v for k, v in paid.items() if k.startswith(f"allowance_{code}")]
    assert found == [Decimal(pay)]


def test_the_caposquadra_is_in_the_percentages_of_the_pmi() -> None:
    """Art. 24 point 4: 1,934.38 x 110% = 2,127.82."""
    paid = _items(building_payslip(f"{_PMI} 3 operaio caposquadra", hours=173))
    assert paid["riposi_annui"] == Decimal("105.33")
    assert paid["cassa_edile"] == Decimal("393.65")


@_BOTH
def test_a_superminimo_absorbs_the_tunnel(ccnl: str) -> None:
    """Coop art. 88, PMI art. 52: not one given for merit."""
    given = IndividualElement(
        "superminimo", Decimal(50), absorbable=True, as_of=date(2026, 3, 1)
    )
    paid = _items(
        building_payslip(f"{ccnl} 5 impiegato lavori_galleria", individual=(given,))
    )
    assert paid.get("allowance_GALLERIA", Decimal(0)) == 0
