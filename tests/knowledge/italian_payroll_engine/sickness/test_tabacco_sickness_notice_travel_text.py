"""Tabacco: sickness of impiegati and apprentices, operai notice, trasferta.

CCNL 2025-2028 consolidated text, PDF pages of that file.  Art. 34 (pp. 45
and 46) impiegati: twelve months of comporto with "quattro mesi di stipendio
intero e quattro mesi di mezzo stipendio" under 5 years, five and five from
5 to 10, six and six above 10.  Art. 6 (p. 24) apprentices: "il 100% della
retribuzione normale per un massimo di 6 mesi per ogni anno".  Art. 39
(p. 48) operai: "un preavviso di una settimana", art. 33 paying a 13th and a
14th.  Art. 37 (p. 47): "rimborso delle spese di vitto e alloggio più il 20%
delle spese documentate" when the night is spent away.

The illness runs from 1 January 2026: a month is counted in 30 days, so four,
five and six months end on days 120, 150 and 180.  Level 3A in 2026 pays
2,051.04, plus 42.00 of steps from 2019 and 70.00 from 2012.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import SicknessEpisode, TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_TABACCO = "tabacco-apti"
_ILLNESS = SicknessEpisode("a", date(2026, 1, 1), date(2026, 12, 31))
pytestmark = pytest.mark.census("tabacco-apti")


def _sick_pay(employment: Employment, month: int, *items: str) -> Decimal:
    result = regular_period(
        ccnl_id=_TABACCO, month=month, employment=employment, events=(_ILLNESS,)
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith(items)), Decimal(0)
    )


def _employment(
    level: str, hired: date, contract: Apprentice | Permanent, *, impiegato: bool
) -> Employment:
    return Employment(
        ccnl_id=_TABACCO,
        level_code=level,
        category=WorkerCategory.IMPIEGATO if impiegato else None,
        contract_type=contract,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )


@pytest.mark.parametrize(
    ("hired", "month", "pay"),
    [
        (2025, 4, "2051.04"),
        (2025, 5, "1025.52"),
        (2025, 9, "0"),
        (2019, 5, "2093.04"),
        (2019, 6, "1046.52"),
        (2019, 11, "0"),
        (2012, 6, "2080.25"),
        (2012, 11, "1060.52"),
    ],
    ids=[
        "under5-full",
        "under5-half",
        "under5-none",
        "5to10-full",
        "5to10-half",
        "5to10-none",
        "over10-full",
        "over10-half",
    ],
)
def test_the_months_of_the_impiegati(hired: int, month: int, pay: str) -> None:
    """June above 10 years: day 181 alone is at half, 2,121.04 - 40.79."""
    employment = _employment("3A", date(hired, 1, 1), Permanent(), impiegato=True)

    assert _sick_pay(employment, month, "_intg") == Decimal(pay)


@pytest.mark.parametrize(
    ("month", "pay"),
    [(1, "1549.24"), (3, "1549.24"), (7, "0")],
    ids=["from-day-1", "third-month", "past-six-months"],
)
def test_the_six_months_of_the_apprentice(month: int, pay: str) -> None:
    """INPS share, top-up and waiting days give the normal pay of the month."""
    contract = Apprentice(3, hired_on_unemployment_benefit=False)
    employment = _employment("5", date(2025, 10, 1), contract, impiegato=False)

    assert _sick_pay(employment, month, "_inps", "_intg", "_crnz") == Decimal(pay)


@pytest.mark.parametrize(
    ("level", "amount"), [("5", "455.29"), ("4A", "480.11")], ids=["5", "4a"]
)
def test_the_week_of_the_operai(level: str, amount: str) -> None:
    """Level 5: 1,672.50 x 14/12 / 30 x 7; 4A: 1,763.68 x 14/12 / 30 x 7."""
    leaver = Leaver(_TABACCO, level, date(2025, 3, 1), WorkerCategory.OPERAIO)
    result = terminate(leaver, date(2026, 10, 16), TerminationCause.RESIGNATION)

    assert decision(result, "notice_withheld_from_worker").amount == Decimal(amount)


@pytest.mark.parametrize(
    ("expenses", "overnight", "paid"),
    [("150.00", True, "30.00"), ("87.35", True, "17.47"), ("150.00", False, "0")],
    ids=["150", "rounded", "no-night"],
)
def test_the_fifth_of_the_documented_expenses(
    expenses: str, overnight: bool, paid: str
) -> None:
    """A day outside the municipality; the refund itself is not pay."""
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        overnight=overnight,
        documented_expenses=Decimal(expenses),
        tfr_base="none",
    )
    result = regular_period(ccnl_id=_TABACCO, level_code="5", month=3, events=(event,))
    items = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert sum(items, Decimal(0)) == Decimal(paid)
