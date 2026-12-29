"""The entry pay of a Turismo hire without experience, past the apprenticeship age.

CCNL Turismo of 20 February 2010, art. 95 c. 1 (p. 107): "In caso di
assunzione a tempo indeterminato di lavoratori privi di specifica esperienza
lavorativa nel comparto, qualora in ragione dell'età non trovino
applicazione le disposizioni concernenti il contratto di apprendistato, si
applica per un periodo di dodici mesi il trattamento retributivo previsto
per il livello inferiore a quello di inquadramento."

A level 4 hired on 1 September 2026 with the entry pay (``Permanent.entry_pay``)
is paid as the level below, the 5th (art. 152 as replaced on 5 July 2024):

- October 2026, month 1 of 12: EUR 1,590.27 (level 5 from May 2026), not the
  EUR 1,695.69 of level 4;
- August 2027, month 11: EUR 1,623.09 (level 5 from April 2027);
- September 2027, month 12, past the twelve months: EUR 1,730.69 (level 4
  from April 2027).

A level 7 has no level below: it keeps its EUR 1,412.60.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 9, 1)


def _base(level: str, year: int, month: int, *, entry_pay: bool = True) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code=level,
                contract_type=Permanent(entry_pay=entry_pay),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    (base,) = (i.amount for i in result.pay_items if i.kind == "base_salary_earning")
    return base


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("year", "month", "expected"),
    [(2026, 10, "1590.27"), (2027, 8, "1623.09"), (2027, 9, "1730.69")],
    ids=["first-month", "eleventh-month", "after-twelve-months"],
)
def test_the_entry_pay_is_the_level_below_for_twelve_months(
    *, year: int, month: int, expected: str
) -> None:
    """Art. 95 c. 1: the pay of the level below for the twelve months from the hire."""
    assert _base("4", year, month) == Decimal(expected)


@pytest.mark.census("turismo-federalberghi")
def test_without_the_entry_pay_the_level_is_paid() -> None:
    """The entry pay applies only to the hire the caller states it for."""
    assert _base("4", 2026, 10, entry_pay=False) == Decimal("1695.69")


@pytest.mark.census("turismo-federalberghi")
def test_the_lowest_level_keeps_its_pay() -> None:
    """Level 7 has no level below it."""
    assert _base("7", 2026, 10) == Decimal("1412.60")
