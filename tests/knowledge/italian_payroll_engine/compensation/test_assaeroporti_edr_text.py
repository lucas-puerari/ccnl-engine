"""Assaeroporti art. G22: the EDR, 12 months a year and in the TFR alone.

PDF pp. 39-40: "non legati alla presenza, per 12 mensilità annue e senza
effetti sugli altri istituti/elementi retributivi contrattuali o di legge,
fatta eccezione per il TFR"; "per il personale a tempo parziale [...]
riproporzionati in relazione all'effettivo orario di lavoro".  The quotas and
the notice indemnity without it are in
``test_elements_out_of_every_institute_text``.

By hand, level 5 in 2026: minimo 1233.18 and from July 1289.77, contingenza
520.40, EDR 39.93.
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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("trasporto-aereo-assaeroporti")

_ID = "trasporto-aereo-assaeroporti"
_HIRED = date(2025, 6, 1)
_TABLE = {
    "1S": "59.93",
    "1": "55.12",
    "2A": "51.09",
    "2B": "48.39",
    "3": "45.51",
    "4": "41.85",
    "5": "39.93",
    "6": "38.01",
    "7": "34.93",
    "8": "32.24",
    "9": "27.23",
}


def _run(run: PayrollRun, paid_on: date, weekly_hours: str = "40") -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=paid_on,
            employment=Employment(
                ccnl_id=_ID,
                level_code="5",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                weekly_hours=WeeklyHours(Decimal(weekly_hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )


def _march(weekly_hours: str = "40") -> PeriodResult:
    return _run(PayrollRun.regular(2026, 3), date(2026, 3, 27), weekly_hours)


def _amounts(result: PeriodResult, part: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if part in i.item_id]


def test_the_table_of_the_edr() -> None:
    """The eleven levels of p. 40."""
    on = date(2026, 3, 1)

    assert {
        level.code: a.monthly.value_at(on)
        for level in load_ccnl(_ID).levels
        for a in level.fixed_allowances
        if a.code == "EDR"
    } == {code: Decimal(amount) for code, amount in _TABLE.items()}


def test_twelve_months_and_no_other_institute() -> None:
    """Paid in March, not in the 13th: 1289.77 and 520.40 alone."""
    thirteenth = _run(PayrollRun.thirteenth(2026, 12), date(2026, 12, 18))

    assert _amounts(_march(), "EDR") == [Decimal("39.93")]
    assert _amounts(thirteenth, "EDR") == []
    assert _amounts(thirteenth, "base_salary") == [Decimal("1289.77")]
    assert _amounts(thirteenth, "CONTINGENZA") == [Decimal("520.40")]


def test_the_edr_is_in_the_tfr_base() -> None:
    """1793.51 / 13.5 = 132.85 less 0.50%, 8.97: 123.88."""
    assert _amounts(_march(), "tfr_2026") == [Decimal("123.88")]


def test_a_part_time_takes_its_share() -> None:
    """20 hours of 40: 19.97."""
    assert _amounts(_march("20"), "EDR") == [Decimal("19.97")]
