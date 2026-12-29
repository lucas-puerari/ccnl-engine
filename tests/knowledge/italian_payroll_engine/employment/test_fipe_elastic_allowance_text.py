"""The yearly allowance agreed in place of the FIPE clause premium.

CCNL of 8 February 2018, art. 83 c. 2 (p. 81): "In alternativa alle maggiorazioni
dell'1,5% previste dal precedente articolo, al comma 6, le parti interessate
possono concordare un'indennità annuale in ogni caso pari ad almeno 120 euro non
cumulabili, da corrispondere per quote mensili."  Art. 82 c. 7 prices the added
hours "30% + 1,5%", and c. 2 names c. 6 alone.

A level 4 on 20 of 40 hours, March 2026: the hour is 1,652.69 / 172 = 9.608663.
With an allowance of 120 EUR a year agreed:

- every month pays 120 / 12 = 10.00, whole on half time; 150 a year pays 12.50;
- two hours moved lose their 1.5%: nothing, against 2 x 9.608663 x 0.015 = 0.29;
- two hours added keep 31.5%: 2 x 9.608663 x 1.315 = 25.27 either way;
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
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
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


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("allowance", "monthly"), [("120", "10.00"), ("150", "12.50")], ids=["120", "150"]
)
def test_the_allowance_is_paid_by_monthly_quotas(allowance: str, monthly: str) -> None:
    """A twelfth a month, whole on a part time."""
    assert _quota(_run(allowance)) == [Decimal(monthly)]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("allowance", "kind", "amount"),
    [
        ("120", OvertimeKind.ELASTIC_PLACEMENT, "0"),
        (None, OvertimeKind.ELASTIC_PLACEMENT, "0.29"),
        ("120", OvertimeKind.ELASTIC_INCREASE, "25.27"),
        (None, OvertimeKind.ELASTIC_INCREASE, "25.27"),
    ],
    ids=["moved-allowance", "moved-premium", "added-allowance", "added-premium"],
)
def test_the_allowance_replaces_the_one_and_a_half_percent(
    allowance: str | None, kind: OvertimeKind, amount: str
) -> None:
    """Only the 1.5% of art. 82 c. 6 is replaced; the 31.5% of c. 7 stays."""
    assert _clause_pay(allowance, kind) == Decimal(amount)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_thirteenth_pays_no_quota() -> None:
    """The quotas are monthly, not on the extra months."""
    assert _quota(_run("120", run=PayrollRun.thirteenth(2026, 12))) == []


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_an_allowance_below_120_euro_is_refused() -> None:
    """'In ogni caso pari ad almeno 120 euro'."""
    with pytest.raises(InvalidInputError, match="at least 120"):
        _run("119")
