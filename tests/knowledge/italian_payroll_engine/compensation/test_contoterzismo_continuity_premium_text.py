"""Contoterzismo CAI Agromec, art. 20 bis: the premium of professional continuity.

CCNL 2024-2027, PDF p. 22, page image: "un premio annuo [...] euro 50 al
raggiungimento dei 5 anni di anzianità; euro 150 al raggiungimento dei 10
anni di anzianità; euro 180 al raggiungimento dei 15 anni [...].  Tale somma
potrà essere liquidata mese per mese o in cifra unica nel mese di settembre."

The run pays it month by month, a twelfth: 4.17, 12.50, 15.00.  Art. 19 (p.
21) computes the extra months, the overtime and the other institutes on the
national pay and the second-level pay: the premium is in none of them.  Art.
13 (p. 18) pays a holiday on a Sunday "compreso ogni accessorio".

By hand, level 1 in January 2026, minimo 2292.37:

- an hour of overtime at 29%: 2292.37 / 169 x 1.29 = 17.50;
- TFR at fifteen years: (2292.37 + 15.00) / 13.5 = 170.92.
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_JANUARY = PayrollRun.regular(2026, 1)


def _run(
    hired: date,
    run: PayrollRun = _JANUARY,
    paid: date = date(2026, 1, 30),
    events: tuple[OvertimeEvent, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=paid,
            employment=Employment(
                ccnl_id="contoterzismo-caiagromec",
                level_code="1",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(169)), events=events
            ),
        )
    )


def _premium(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if "PREMIO_CONTINUITA" in i.item_id]


@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        (date(2021, 3, 1), None),
        (date(2021, 1, 1), "4.17"),
        (date(2016, 3, 1), "4.17"),
        (date(2016, 1, 1), "12.50"),
        (date(2011, 1, 1), "15.00"),
    ],
    ids=["under-five", "five", "under-ten", "ten", "fifteen"],
)
def test_a_twelfth_of_the_yearly_premium_a_month(
    hired: date, amount: str | None
) -> None:
    """One amount by the seniority reached, never the whole year."""
    assert _premium(_run(hired)) == ([] if amount is None else [Decimal(amount)])


@pytest.mark.parametrize(
    ("hired", "year"),
    [
        (date(2020, 1, 1), "50.04"),
        (date(2015, 1, 1), "150.00"),
        (date(2010, 1, 1), "180.00"),
    ],
    ids=["five", "ten", "fifteen"],
)
def test_the_year_pays_the_premium_once(hired: date, year: str) -> None:
    """The twelve months of 2026 make the yearly amount, to the cent of a month."""
    paid = [
        amount
        for month in range(1, 13)
        for amount in _premium(
            _run(hired, PayrollRun.regular(2026, month), date(2026, month, 28))
        )
    ]

    assert len(paid) == 12
    assert sum(paid) == Decimal(year)


@pytest.mark.parametrize(
    ("run", "paid"),
    [
        (PayrollRun.thirteenth(2026, 12), date(2026, 12, 15)),
        (PayrollRun.fourteenth(2026, 7), date(2026, 7, 15)),
    ],
    ids=["thirteenth", "fourteenth"],
)
def test_the_extra_months_leave_it_out(run: PayrollRun, paid: date) -> None:
    """The pay of art. 19 alone, 2342.66 from June 2026."""
    result = _run(date(2010, 1, 1), run, paid)

    assert _premium(result) == []
    assert Decimal("2342.66") in {i.amount for i in result.pay_items}


def test_the_overtime_leaves_it_out() -> None:
    """One hour on a weekday: 17.50, with the premium 17.61."""
    result = _run(
        date(2010, 1, 1), events=(OvertimeEvent(date(2026, 1, 20), Decimal(1)),)
    )

    assert [i.amount for i in result.pay_items if "overtime" in i.kind] == [
        Decimal("17.50")
    ]


def test_the_absences_leave_it_whole() -> None:
    """The daily quota is the month of art. 19 over 26: no premium in it."""
    ccnl = load_ccnl("contoterzismo-caiagromec")

    assert not any(
        a.absence_relevant for level in ccnl.levels for a in level.fixed_allowances
    )


def test_the_tfr_counts_it() -> None:
    """Art. 26 sends to L. 297/1982: 170.92 less 0.50% (art. 3), 159.38."""
    (quota,) = [
        i for i in _run(date(2010, 1, 1)).pay_items if i.item_id.startswith("tfr_2026")
    ]

    assert quota.amount == Decimal("159.38")
