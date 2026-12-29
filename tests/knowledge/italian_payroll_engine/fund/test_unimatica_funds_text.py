"""Informatica PMI (Unimatica): the funds and the cash allowance.

Printed edition of 2021.

- Art. 7 (pp. 21-23): the bilateral funds cost the firm 18 + 6 + 28 + 8 + 12 = 72
  euro a year, 6.00 a month; 60 with an RLS of its own, 5.00; 3 less a year for a
  part-timer up to 20 hours: 5.75 and 4.75.  The firm that stays out pays "un
  elemento retributivo aggiuntivo pari ad euro 25,00 lordi, mensili per tredici
  mensilita'", "escluso il TFR", in proportion to the hours: 25 x 20 / 39 = 12.82.
- Art. 7 (p. 23): ENFEA Salute, 10.00 a month of the firm "superato il periodo di
  prova", and 1.00 of INPS solidarity.  A part-timer owes it whole.
- Art. 59 (p. 103): Fondapi, 1.2% each.  Level 5 hired in 2020, 2,065.18 + 40.29 =
  2,105.47: 25.27, and 2.53 of solidarity.
- Art. 83 (p. 125): 7% of minimo and contingenza, (1,529.38 + 525.47) x 7% = 143.84.

The TFR of the month is 2,105.47 / 13.5 less 0.5%: 155.96 - 10.53 = 145.43.  The
25.00 leave it but for the 0.5% on them: 145.31.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import PensionFundEnrolment
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, run

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_ID = "informatica-pmi-unimatica"
_PAID = frozenset({"enfea_salute", "bilateralita_confapi"})
_RLS = frozenset({"enfea_salute", "bilateralita_confapi_rls"})
_OUT = frozenset[str]()


def _posted(
    funds: frozenset[str],
    *parts: str,
    hours: int = 39,
    month: int = 9,
    thirteenth: bool = False,
    hired: date = date(2020, 1, 1),
    probation_until: date | None = None,
    fund: PensionFundEnrolment | None = None,
    roles: frozenset[str] = _OUT,
) -> list[Decimal]:
    result = run(
        month,
        ccnl=_ID,
        level="5",
        category=IMPIEGATO,
        hired=hired,
        probation_until=probation_until,
        week=(hours, 39),
        thirteenth=thirteenth,
        funds=funds,
        fund=fund,
        roles=roles,
    )
    return [i.amount for i in result.pay_items if any(p in i.item_id for p in parts)]


@pytest.mark.parametrize(
    ("funds", "hours", "amount"),
    [
        (_PAID, 39, "6.00"),
        (_RLS, 39, "5.00"),
        (_PAID, 20, "5.75"),
        (_RLS, 20, "4.75"),
        (_PAID, 21, "6.00"),
    ],
    ids=["no-rls", "rls", "part-time", "part-time-rls", "over-20-hours"],
)
def test_the_bilateral_funds(funds: frozenset[str], hours: int, amount: str) -> None:
    """A twelfth of 72, 60, 69 and 57 euro, and no element beside it."""
    assert _posted(funds, "bilateralita", hours=hours) == [Decimal(amount)]


@pytest.mark.parametrize(
    ("hours", "month", "thirteenth", "amount"),
    [(39, 9, False, "25.00"), (20, 9, False, "12.82"), (39, 12, True, "25.00")],
    ids=["month", "part-time", "thirteenth"],
)
def test_the_firm_out_of_the_bilateral_funds(
    hours: int, month: int, thirteenth: bool, amount: str
) -> None:
    """One element of 25.00, thirteen times, by the hours of the worker."""
    posted = _posted(
        _OUT, "bilateralita", hours=hours, month=month, thirteenth=thirteenth
    )
    assert posted == [Decimal(amount)]


def test_the_element_stays_out_of_the_tfr() -> None:
    """The share of the month loses only the 0.5% due on the 25.00."""
    assert _posted(_PAID, "tfr") == [Decimal("145.43")]
    assert _posted(_OUT, "tfr") == [Decimal("145.31")]


def test_the_health_fund() -> None:
    """10.00 whole for a part-timer, nothing in the periodo di prova."""
    due = [Decimal("10.00"), Decimal("1.00")]
    assert _posted(_PAID, "enfea_salute") == due
    assert _posted(_PAID, "enfea_salute", hours=20) == due
    hired = date(2026, 8, 3)
    probation = date(2026, 11, 2)
    assert _posted(_PAID, "enfea_salute", hired=hired, probation_until=probation) == []


def test_the_pension_fund() -> None:
    """1.2% of the worker and of the firm, and 10% of the latter to the INPS."""
    enrolled = PensionFundEnrolment("FONDAPI", Decimal("0.012"), tfr_to_fund=True)
    posted = _posted(_PAID, "pension_fund", "pension_solidarity", fund=enrolled)
    assert sorted(posted) == [Decimal("2.53"), Decimal("25.27"), Decimal("25.27")]


def test_the_enrolment_fee_of_the_pension_fund() -> None:
    """Art. 59 (p. 104): 11.36 "in parti eguali", 5.68 with the first 25.27."""
    enrolled = PensionFundEnrolment(
        "FONDAPI", Decimal("0.012"), tfr_to_fund=True, enrolled_on=date(2026, 9, 3)
    )
    posted = _posted(_PAID, "pension_fund", fund=enrolled)
    assert posted == [Decimal("30.95"), Decimal("30.95")]


def test_the_fixed_terms_of_the_health_fund() -> None:
    """Art. 7 (p. 23): contracts "di durata non inferiore a 6 mesi"."""
    funds = {f.code: f for f in load_ccnl(_ID).parameters.health_funds}
    assert funds["enfea_salute"].minimum_fixed_term_months == 6


def test_the_cash_allowance() -> None:
    """For the role that handles cash, and for no other."""
    cash = frozenset({"maneggio_denaro"})
    assert _posted(_PAID, "MANEGGIO", roles=cash) == [Decimal("143.84")]
    assert _posted(_PAID, "MANEGGIO") == []
