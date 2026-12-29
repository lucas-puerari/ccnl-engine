"""The yearly allowance agreed in place of the Turismo clause premiums.

CCNL Turismo of 20 February 2010, art. 76 c. 2 (p. 99): "In alternativa alle
maggiorazioni dell'1,5% previste dai precedenti articoli 74 e 75, a fronte
dell'applicazione di clausole flessibili e/o elastiche le parti interessate
possono concordare un'indennità annuale in ogni caso pari ad almeno 120 euro
non cumulabili, da corrispondere per quote mensili."  Art. 75 c. 2 (pp.
98-99) prices the added hours "almeno nella misura del 31,5% (30% + 1,5%)".

A level 4 on 20 of 40 hours, March 2026: the hour is 1,660.69 / 172 =
9.655174.  With an allowance of 120 EUR a year agreed:

- every month pays 120 / 12 = 10.00, whole although the worker is on half
  time ("per quote mensili"); 150 a year pays 12.50;
- two hours moved under a flexible clause lose their 1.5%: nothing (without
  the allowance 2 x 9.655174 x 0.015 = 0.29);
- two hours added under an elastic clause keep the 30%: 2 x 9.655174 x 1.30
  = 25.1035, EUR 25.10 (without the allowance 1.315: 25.39);
- the quota is not in the hourly base (art. 76 c. 1 keeps the premiums it
  replaces out of the retribuzione);
- the 13th does not pay a quota, and 119 a year is below the minimum.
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
    PeriodResult,
)
from italian_payroll_engine.compensation.elastic_allowance.rules import ALLOWANCE_CODE
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_HIRED = date(2025, 1, 1)


def _run(
    allowance: str | None,
    kind: OvertimeKind | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    events = (
        ()
        if kind is None
        else (OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=kind),)
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27) if run is None else date(2026, 12, 15),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                elastic_clause_allowance=None
                if allowance is None
                else Decimal(allowance),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _quota(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == ALLOWANCE_CODE
    ]


def _clause_pay(allowance: str | None, kind: OvertimeKind) -> Decimal:
    items = _run(allowance, kind).pay_items
    return sum((i.amount for i in items if i.item_id.endswith("_evt0")), Decimal(0))


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("allowance", "monthly"), [("120", "10.00"), ("150", "12.50")], ids=["120", "150"]
)
def test_the_allowance_is_paid_by_monthly_quotas(allowance: str, monthly: str) -> None:
    """A twelfth a month, whole on a part time."""
    assert _quota(_run(allowance)) == [Decimal(monthly)]


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("allowance", "kind", "amount"),
    [
        ("120", OvertimeKind.ELASTIC_PLACEMENT, "0"),
        (None, OvertimeKind.ELASTIC_PLACEMENT, "0.29"),
        ("120", OvertimeKind.ELASTIC_INCREASE, "25.10"),
        (None, OvertimeKind.ELASTIC_INCREASE, "25.39"),
    ],
    ids=["moved-allowance", "moved-premium", "added-allowance", "added-premium"],
)
def test_the_allowance_replaces_the_one_and_a_half_percent(
    allowance: str | None, kind: OvertimeKind, amount: str
) -> None:
    """Only the 1.5% of arts. 74 and 75 is replaced; the 30% of art. 75 stays."""
    assert _clause_pay(allowance, kind) == Decimal(amount)


@pytest.mark.census("turismo-federalberghi")
def test_the_thirteenth_pays_no_quota() -> None:
    """The quotas are monthly, not on the extra months."""
    assert _quota(_run("120", run=PayrollRun.thirteenth(2026, 12))) == []


@pytest.mark.census("turismo-federalberghi")
def test_an_allowance_below_120_euro_is_refused() -> None:
    """'In ogni caso pari ad almeno 120 euro'."""
    with pytest.raises(InvalidInputError, match="at least 120"):
        _run("119")
