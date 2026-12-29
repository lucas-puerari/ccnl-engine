"""Building cooperatives and building PMI: the contributions a national text fixes.

Cooperatives: CCNL of 24 May 2004 (CNEL 657) with the renewals; PMI: text of Confapi
Aniem of 15 April 2025, PDF pages.  March 2026, operaio of level 3, 173 hours: 1,964.85
and 1,934.38.

- 2.25% of the Cassa, 5/6 the firm and 1/6 the operaio (coop 2018 p. 11, PMI art. 36):
  1.875% and 0.375%; quota nazionale 0.18% x 1.2345 = 0.22221% each;
- training and safety 1% (coop 2022 p. 5; PMI art. 21, p. 55), qualification 0.20%,
  prepensionamenti 0.20%;
- employment fund 0.10%: coops, suspended for 2026 and 2027 by the accord of 8 October
  2025 they signed (ANCE print, pp. 330-332); PMI, due (art. 95, p. 169);
- pension: Cooperlavoro (coop 2018 p. 25) 10.00 x 127 / 100 = 12.70 a month; Fondapi
  (PMI Allegato Y, p. 244) 0.0890 x 173 = 15.40, 15 to the euro; an impiegato of level
  5 15.30 and 15.00.  Who enrols 1.10%: coops on minimo, contingenza and EDR; PMI on
  the TFR pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    IndividualElement,
    PensionFundEnrolment,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_COOP, _PMI = "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
_FUNDS = (
    "cassa_edile_contributi",
    "quota_nazionale",
    "formazione_sicurezza",
    "fondo_qualificazione_settore",
    "fondo_prepensionamenti",
    "fondo_incentivo_occupazione",
)


def _shares(
    worker: str,
    side: str,
    hours: int | None = 173,
    individual: tuple[IndividualElement, ...] = (),
) -> dict[str, str]:
    """Return the shares of the national funds by code.

    Returns:
        The amount of ``side`` for each fund that charges one.
    """
    result = building_payslip(worker, hours=hours, individual=individual)
    return {
        code: str(item.amount)
        for item in result.pay_items
        for code in _FUNDS
        if item.item_id.startswith(code) and item.item_id.endswith(f"_{side}")
    }


@pytest.mark.parametrize(
    ("ccnl", "cassa", "quota"),
    [(_COOP, "7.37", "4.37"), (_PMI, "7.25", "4.30")],
    ids=["coop", "pmi"],
)
def test_the_operaio_pays_two(ccnl: str, cassa: str, quota: str) -> None:
    """0.375% to the Cassa and the quota nazionale, off the net."""
    assert _shares(f"{ccnl} 3 operaio", "emp") == {
        "cassa_edile_contributi": cassa,
        "quota_nazionale": quota,
    }


def test_the_cooperative_pays_five() -> None:
    """No employment fund in 2026."""
    assert _shares(f"{_COOP} 3 operaio", "er") == {
        "cassa_edile_contributi": "36.84",
        "quota_nazionale": "4.37",
        "formazione_sicurezza": "19.65",
        "fondo_qualificazione_settore": "3.93",
        "fondo_prepensionamenti": "3.93",
    }


def test_the_pmi_pays_six() -> None:
    """The employment fund stays due."""
    assert _shares(f"{_PMI} 3 operaio", "er") == {
        "cassa_edile_contributi": "36.27",
        "quota_nazionale": "4.30",
        "formazione_sicurezza": "19.34",
        "fondo_qualificazione_settore": "3.87",
        "fondo_prepensionamenti": "3.87",
        "fondo_incentivo_occupazione": "1.93",
    }


@pytest.mark.parametrize(
    ("ccnl", "amount"), [(_COOP, "38.72"), (_PMI, "38.14")], ids=["coop", "pmi"]
)
def test_a_superminimo_is_in_the_paga_base_di_fatto(ccnl: str, amount: str) -> None:
    """100.00 more in the elements of the point 3."""
    merit = IndividualElement("merito", Decimal(100))
    paid = _shares(f"{ccnl} 3 operaio", "er", individual=(merit,))
    assert paid["cassa_edile_contributi"] == amount


@pytest.mark.parametrize("ccnl", [_COOP, _PMI], ids=["coop", "pmi"])
def test_an_impiegato_has_none(ccnl: str) -> None:
    """The Casse register the operai."""
    assert _shares(f"{ccnl} 5 impiegato", "emp", None) == {}
    assert _shares(f"{ccnl} 5 impiegato", "er", None) == {}


@pytest.mark.parametrize(
    ("ccnl", "day", "rate"),
    [
        (_COOP, date(2025, 12, 31), "0.0010"),
        (_COOP, date(2026, 1, 1), "0"),
        (_COOP, date(2027, 12, 31), "0"),
        (_COOP, date(2028, 1, 1), "0.0010"),
        (_PMI, date(2026, 1, 1), "0.0010"),
    ],
)
def test_the_employment_fund(ccnl: str, day: date, rate: str) -> None:
    """Two years of suspension for who signed the accord."""
    funds = load_ccnl(ccnl).parameters.health_funds
    fund = next(f for f in funds if f.code == "fondo_incentivo_occupazione")
    assert fund.employer is not None
    assert fund.employer.rate is not None
    assert fund.employer.rate.value_at(day) == Decimal(rate)


@pytest.mark.parametrize(
    ("worker", "amount"),
    [
        (f"{_COOP} 1 operaio", "10.00"),
        (f"{_COOP} 2 operaio", "11.40"),
        (f"{_COOP} 3 operaio", "12.70"),
        (f"{_COOP} 4 operaio", "13.65"),
        (f"{_COOP} 5 impiegato", "15.30"),
        (f"{_COOP} 6 impiegato", "18.00"),
        (f"{_COOP} 7Q quadro", "21.00"),
        (f"{_COOP} 8 impiegato", "25.00"),
        (f"{_PMI} 1 operaio", "12"),
        (f"{_PMI} 2 operaio", "14"),
        (f"{_PMI} 3 operaio", "15"),
        (f"{_PMI} 4 operaio", "17"),
        (f"{_PMI} 5 impiegato", "15.00"),
        (f"{_PMI} 7 impiegato", "20.00"),
    ],
)
def test_the_contractual_contribution(worker: str, amount: str) -> None:
    """Of the employer, for every worker, enrolled or not."""
    hours = 173 if worker.endswith("operaio") else None
    result = building_payslip(worker, hours=hours)
    (paid,) = [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("pension_fund_employer")
    ]
    assert paid == Decimal(amount)


def test_who_enrols_in_cooperlavoro() -> None:
    """1.10% of 1,735.66 + 525.21 + 10.33 = 24.98, with the 15.30 (2010, p. 27)."""
    employment = Employment(
        ccnl_id=_COOP,
        level_code="5",
        category=WorkerCategory.IMPIEGATO,
        seniority=new_hire(),
        pension_fund=PensionFundEnrolment(
            "COOPERLAVORO", Decimal("0.011"), tfr_to_fund=True
        ),
        contract_type=Permanent(),
    )
    result = regular_period(
        employment=employment, month=3, current_year=employment_only()
    )
    paid = {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}
    assert paid["pension_fund_employee"] == Decimal("24.98")
    assert paid["pension_fund_employer"] == Decimal("40.28")
