"""The quattordicesima liquidated months after a parental leave.

Turismo, ipotesi of 5 July 2024 (p. 46, PDF a84052fc9e30), art. 161 cc. 5-6,
and FIPE, renewal of 5 June 2024 (PDF b133dcca1351), art. 184 c. 6: until 1
December 2027 the months of parental leave accrue no quattordicesima; the
tredicesima keeps them.

A level 4 hired on 1 January 2026, in parental leave the whole of March, leaves
on 31 May: the May payslip pays 4/12 of the quattordicesima (January, February,
April and May) and 5/12 of the tredicesima.  The leave is in no event of May:
the state of the months before records it.

- Turismo Federalberghi, 1,695.69: 565.23 and 706.54;
- small hotels, 1,688.98: 562.99 and 703.74;
- FIPE and its collective catering, 1,652.69 in May: 550.90 and 688.62.

FIPE sums the days of the fractions of month: a twelfth every thirty and one
for a rest of fifteen or more.  So the days of the last month need those of the
earlier ones:

- ten days in March and ten in May: 21 + 21 = 42 days worked, one twelfth
  (the rest is 12), with January, February and April 4/12, 550.90; the run of
  May alone paid 5/12, 688.62;
- twenty in March and twenty in May: 11 + 11 = 22 days, one twelfth, 4/12
  again; the run of May alone paid 3/12, 413.17.
"""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

_HIRED = date(2026, 1, 1)
_ENGINE = PayrollEngine.bundled()


def _leave(month: int, first: int, last: int) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(2026, month, first),
        date(2026, month, last),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )


_LEAVE = _leave(3, 1, 31)


def _last_ratei(ccnl_id: str, *leaves: ParentalLeaveEvent) -> dict[str, Decimal]:
    """Run January to May, one month on the state of the one before.

    Returns:
        The extra months the May payslip pays, by name.
    """
    worker = Employment(
        ccnl_id=ccnl_id,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_HIRED, None),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )
    ended = EmploymentPeriod(
        _HIRED, date(2026, 5, 31), TerminationCause.MUTUAL_AGREEMENT
    )
    state, paid = fresh_tax_year(2026), {}
    for month in range(1, 6):
        events = tuple(x for x in leaves if x.started_on.month == month)
        result = _ENGINE.calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, month),
                payment_date=date(2026, month, 28),
                employment=worker
                if month < 5
                else replace(worker, employment_period=ended),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(events=events),
                opening_state=state,
            )
        )
        state = result.closing_state
        paid = {
            name: sum(
                (i.amount for i in result.pay_items if name in i.item_id), Decimal(0)
            )
            for name in ("thirteenth", "fourteenth")
        }
    return paid


@pytest.mark.parametrize(
    ("ccnl_id", "thirteenth", "whole", "reduced"),
    [
        ("turismo-federalberghi", "706.54", "706.54", "565.23"),
        ("turismo-federalberghi-alberghi-minori", "703.74", "703.74", "562.99"),
        ("pubblici-esercizi-fipe-angem", "688.62", "688.62", "550.90"),
        (
            "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
            "688.62",
            "688.62",
            "550.90",
        ),
    ],
)
def test_a_leave_of_an_earlier_month_takes_its_twelfth(
    ccnl_id: str, thirteenth: str, whole: str, reduced: str
) -> None:
    """The fourteenth loses March, the thirteenth does not."""
    assert _last_ratei(ccnl_id) == {
        "thirteenth": Decimal(thirteenth),
        "fourteenth": Decimal(whole),
    }
    assert _last_ratei(ccnl_id, _LEAVE) == {
        "thirteenth": Decimal(thirteenth),
        "fourteenth": Decimal(reduced),
    }


@pytest.mark.parametrize(
    "ccnl_id",
    [
        "pubblici-esercizi-fipe-angem",
        "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
    ],
)
@pytest.mark.parametrize("last", [11, 21], ids=["ten-days", "twenty-days"])
def test_the_fractions_of_two_months_are_summed(ccnl_id: str, last: int) -> None:
    """From the 2nd of March and of May: one twelfth for the two months."""
    leaves = (_leave(3, 2, last), _leave(5, 2, last))

    assert _last_ratei(ccnl_id, *leaves) == {
        "thirteenth": Decimal("688.62"),
        "fourteenth": Decimal("550.90"),
    }


def test_a_ccnl_without_the_clause_keeps_the_month() -> None:
    """Commercio: the two extra months are the same."""
    leave = _last_ratei("commercio-confcommercio", _LEAVE)

    assert leave == _last_ratei("commercio-confcommercio")
