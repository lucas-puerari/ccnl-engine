"""Edilizia ANCE operai: the pay by the hour, the holidays, the Cassa Edile, the TFR.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pages.
March 2026, 176 hours, level 3: the monthly amounts over 173 (art. 11, p. 14),
in cents as the table of Allegato A prints them (p. 110: 8,40), times 176 are
1,478.40 of minimo, 528.00 of ex contingenza and 10.56 of EDR.

- Art. 5-bis (p. 12) and art. 18 (p. 19), on the elements of art. 24 nn. 3 and
  4, 2,006.40 without the EDR: 4.95% for the riposi paid with the pay, 99.32;
  18.5% for ferie and gratifica natalizia, 371.18, of which 14.2% net, 284.91,
  goes to the Cassa Edile (annex D, p. 114).  In Napoli the indennità
  territoriale of 1.439 an hour, 253.26, is in the base: 111.85 and 418.04.
- Art. 17 (pp. 18-19): a holiday pays eight hours, 9.6 to the levels b) and c):
  67.20 of minimo at level 3, 5.81 x 9.6 = 55.78 at the row b).
- Art. 77 (p. 68), caposquadra: 10% of the elements of n. 3, at level 4 208.56 a
  month, 212.18 on 176 hours.  At level 1 he may not have less than the operaio
  qualificato: 1,823.74 - 1,630.23 = 193.51, 196.87 on 176 hours, beside the 10%
  of his own elements, 163.02, 165.85.
- Art. 33 (p. 35), a closed list: minimo, contingenza, the 4.95% and the 18.5%,
  2,476.90 / 13.5 = 183.47, less the 0.50% of L. 297/1982 on the INPS base of
  2,487, 12.44: 171.03.  Ten hours of overtime, 153.86, take the 0.50% off and
  add nothing: 170.26.  The 10% of a caposquadra is not in the list, the 4.95% and
  the 18.5% on it are: level 4, 2,667.88 / 13.5 - 14.46 = 183.16.
- Art. 78 (p. 69), part time of 20 hours, ten hours at 11.397225: supplementary
  or added by an elastic clause 20%, 136.77; moved by a flexible clause the 10%
  alone, 11.40.
- Annex A (p. 110): the monthly minimi of the four levels; of the rows b) and c)
  the hourly minimo printed, over 208.
- Art. 12 (p. 15), EVR: Napoli pays 0.32 an hour at level 3 from October 2026,
  56.32 on 176 hours, and "non avrà incidenza sui singoli istituti": the riposi stay
  on minimo, contingenza and 1.44 of indennità territoriale, 2,259.84 x 4.95%.
  One the employer states, 55.36 a month, adds 55.36 and nothing to an hour of
  overtime; an indennità territoriale of the same sum adds 23.45% of it, 68.34, and
  the 15% of the railway site 8.30 more.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import SecondLevelAgreement, SecondLevelElement
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-ance")

_LEVEL_3 = "edilizia-ance 3 operaio"
_TEN = OvertimeEvent(event_date=date(2026, 3, 10), hours=Decimal(10))


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("level", "hourly"),
    [("D1", ("5.55", "5.81", "6.07")), ("D2", ("4.94", "5.17", "5.40"))],
)
def test_the_rows_b_and_c_of_annex_a(level: str, hourly: tuple[str, ...]) -> None:
    """The printed hourly minimo of each tranche times 208."""
    salary = load_ccnl("edilizia-ance").level_by_code(level).base_salary
    starts = (date(2025, 2, 1), date(2026, 3, 1), date(2027, 3, 1))
    assert [salary.value_at(day) / 208 for day in starts] == [
        Decimal(amount) for amount in hourly
    ]


@pytest.mark.parametrize(
    ("level", "monthly"),
    [
        ("1", ("1067.36", "1117.36", "1167.36")),
        ("2", ("1248.81", "1307.31", "1365.81")),
        ("3", ("1387.56", "1452.56", "1517.56")),
        ("4", ("1494.31", "1564.31", "1634.31")),
    ],
)
def test_the_minimi_of_annex_a(level: str, monthly: tuple[str, ...]) -> None:
    """The table of the levels, February 2025, March 2026 and March 2027."""
    salary = load_ccnl("edilizia-ance").level_by_code(level).base_salary
    starts = (date(2025, 2, 1), date(2026, 3, 1), date(2027, 3, 1))
    assert [salary.value_at(day) for day in starts] == [Decimal(m) for m in monthly]


def test_the_evr_of_napoli_has_no_incidence() -> None:
    """Art. 12: out of the 4.95% and of the 18.5%; Art. 38: on 173 hours at most."""
    items = _items(building_payslip(_LEVEL_3, 10, hours=176, province="IT-NA"))
    assert items["allowance_evr"] == Decimal("55.36")
    assert items["riposi_annui"] == Decimal("111.86")


def _stated(code: str) -> SecondLevelElement:
    return SecondLevelElement(
        code=code,
        monthly=Decimal("55.36"),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=date(2026, 1, 1),
        extra_months=False,
        tfr_relevant=False,
    )


@pytest.mark.parametrize(
    ("code", "role", "added"),
    [
        ("evr", "", "55.36"),
        ("evr", " armamento_ferroviario", "55.36"),
        ("indennita_territoriale", "", "68.34"),
        ("indennita_territoriale", " armamento_ferroviario", "76.64"),
    ],
)
def test_a_stated_element_in_the_percentages(code: str, role: str, added: str) -> None:
    """Art. 12: the EVR alone; art. 24 n. 3: the indennità is in the base."""
    worker = _LEVEL_3 + role
    plain = building_payslip(worker, hours=173).period_gross
    paid = building_payslip(worker, hours=173, elements=(_stated(code),)).period_gross
    assert paid - plain == Decimal(added)


@pytest.mark.parametrize(
    ("code", "pay"), [("evr", "153.86"), ("indennita_territoriale", "158.18")]
)
def test_a_stated_element_in_the_overtime_hour(code: str, pay: str) -> None:
    """Art. 24 n. 3: ten hours at 135%, with 0.32 more an hour for the indennità."""
    elements = (_stated(code),)
    plain = building_payslip(_LEVEL_3, hours=173, elements=elements)
    paid = building_payslip(_LEVEL_3, hours=173, elements=elements, events=(_TEN,))
    assert paid.period_gross - plain.period_gross == Decimal(pay)


def test_the_hours_are_paid_over_173() -> None:
    """Art. 11: each monthly element over 173, times the hours worked."""
    items = _items(building_payslip(_LEVEL_3, hours=176))
    assert items["base_salary"] == Decimal("1478.40")
    assert items["allowance_CONTINGENZA"] == Decimal("528.00")
    assert items["allowance_EDR"] == Decimal("10.56")


def test_the_row_b_is_paid_over_208() -> None:
    """Art. 11: 160 hours at 5.81, the ex contingenza at 512.87 / 208 = 2.47."""
    items = _items(building_payslip("edilizia-ance D1 operaio", hours=160))
    assert items["base_salary"] == Decimal("929.60")
    assert items["allowance_CONTINGENZA"] == Decimal("395.20")


@pytest.mark.parametrize(
    ("province", "riposi", "ferie", "net"),
    [(None, "99.32", "371.18", "284.91"), ("IT-NA", "111.85", "418.04", "320.87")],
    ids=["national", "napoli"],
)
def test_the_riposi_and_the_cassa_edile(
    province: str | None, riposi: str, ferie: str, net: str
) -> None:
    """Arts. 5-bis and 18: 4.95% in cash, 18.5% accrued at 14.2% net."""
    items = _items(building_payslip(_LEVEL_3, hours=176, province=province))
    assert items["riposi_annui"] == Decimal(riposi)
    assert items["cassa_edile"] == Decimal(ferie)
    assert items["cassa_edile_accrual"] == Decimal(net)


def test_the_provincial_elements_of_an_hour() -> None:
    """Art. 12 and the agreement of Napoli: 1.439, 0.81 and 0.31 an hour."""
    items = _items(building_payslip(_LEVEL_3, hours=176, province="IT-NA"))
    assert items["allowance_its"] == Decimal("253.26")
    assert items["allowance_mensa"] == Decimal("142.56")
    assert items["allowance_trasporto"] == Decimal("54.56")


@pytest.mark.parametrize(
    ("level", "month", "minimo"),
    [("3", 3, "67.20"), ("3", 10, "67.20"), ("D1", 3, "55.78")],
    ids=["level_3", "fourth_of_october", "row_b"],
)
def test_a_holiday(level: str, month: int, minimo: str) -> None:
    """Art. 17: eight hours, 9.6 for the discontinui, on a Sunday too."""
    worker = f"edilizia-ance {level} operaio"
    plain = _items(building_payslip(worker, month, hours=176, holidays=0))
    paid = _items(building_payslip(worker, month, hours=176, holidays=1))
    assert paid["base_salary"] - plain["base_salary"] == Decimal(minimo)


def test_a_holiday_is_in_the_riposi_and_the_cassa_edile() -> None:
    """Arts. 5-bis and 18: 91.18 x 4.95% = 4.51 and x 18.5% = 16.87."""
    plain = _items(building_payslip(_LEVEL_3, hours=176, holidays=0))
    paid = _items(building_payslip(_LEVEL_3, hours=176, holidays=1))
    riposi = paid["riposi_annui"] - plain["riposi_annui"]
    ferie = paid["cassa_edile"] - plain["cassa_edile"]
    assert abs(riposi - Decimal("4.51")) <= Decimal("0.01")
    assert abs(ferie - Decimal("16.87")) <= Decimal("0.01")


def test_a_caposquadra() -> None:
    """Art. 77: 10% of the elements of art. 24 n. 3."""
    items = _items(building_payslip("edilizia-ance 4 operaio caposquadra", hours=176))
    assert items["allowance_CAPOSQUADRA"] == Decimal("212.18")


def test_a_caposquadra_has_the_pay_of_a_qualificato() -> None:
    """Art. 77: level 1 raised to level 2, and the 10% beside it."""
    items = _items(building_payslip("edilizia-ance 1 operaio caposquadra", hours=176))
    assert items["allowance_CAPOSQUADRA_QUALIFIED_INTEGRATION"] == Decimal("196.87")
    assert items["allowance_CAPOSQUADRA"] == Decimal("165.85")


@pytest.mark.parametrize(
    ("worker", "overtime", "quota"),
    [
        (_LEVEL_3, False, "171.03"),
        (_LEVEL_3, True, "170.26"),
        ("edilizia-ance 4 operaio caposquadra", False, "183.16"),
    ],
    ids=["month", "overtime", "caposquadra"],
)
def test_the_tfr_of_the_list_of_art_33(
    worker: str, *, overtime: bool, quota: str
) -> None:
    """The elements of the closed list over 13.5, less the 0.50%."""
    result = building_payslip(worker, hours=176, events=(_TEN,) if overtime else ())
    assert tfr_quota(result) == Decimal(quota)
    assert "supplement_tfr_not_read" not in {i.code for i in result.notices}


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (OvertimeKind.SUPPLEMENTARY, "136.77"),
        (OvertimeKind.ELASTIC_INCREASE, "136.77"),
        (OvertimeKind.ELASTIC_PLACEMENT, "11.40"),
    ],
    ids=["supplementary", "added", "moved"],
)
def test_the_hours_of_a_part_time(kind: OvertimeKind, pay: str) -> None:
    """Art. 78: 20% on the hours more, 10% on the hours moved."""
    event = OvertimeEvent(event_date=date(2026, 3, 10), hours=Decimal(10), kind=kind)
    result = building_payslip(_LEVEL_3, hours=80, weekly=20, events=(event,))
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal(pay)]


@pytest.mark.parametrize(
    ("level", "pay"),
    [
        ("1", "1136.96"),
        ("2", "1330.56"),
        ("3", "1478.40"),
        ("4", "1591.04"),
        ("D2", "909.92"),
    ],
)
def test_the_hours_of_the_minimo(level: str, pay: str) -> None:
    """Annex A (p. 110): 176 hours at 6.46, 7.56, 8.40, 9.04; row c) at 5.17."""
    items = _items(building_payslip(f"edilizia-ance {level} operaio", hours=176))

    assert items["base_salary"] == Decimal(pay)


@pytest.mark.parametrize(
    ("hours", "share", "solidarity"),
    [(176, "12.10", "1.21"), (100, "8.25", "0.83")],
    ids=["month", "floor-of-120-hours"],
)
def test_the_sanedil_contribution(hours: int, share: str, solidarity: str) -> None:
    """Sanedil (p. 102): 0.60% of minimo, contingenza, EDR, on 120 hours at least.

    8.40, 3.00 and 0.06 an hour: 2,016.96 on 176 hours, 1,375.20 on the floor; the
    firm pays 10% of solidarity on it.
    """
    items = building_payslip(_LEVEL_3, hours=hours).pay_items
    paid = {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in items
        if i.item_id.startswith("sanedil_")
    }

    assert paid == {"er": Decimal(share), "solidarity": Decimal(solidarity)}
