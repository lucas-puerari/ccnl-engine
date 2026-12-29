"""Logistica: the pay of a day by the section of the employer.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 61 c. 3 (p. 86, Sezione prima): "La retribuzione giornaliera del
  personale si ottiene dividendo la retribuzione mensile per 22", by 26 for the
  non-travelling staff on six days;
- art. 73 c. 5 (p. 94, Sezione seconda): "La quota oraria di retribuzione è
  fissata nella misura di 1/168 mentre quella giornaliera è fissata nella
  misura di 1/26", without an exception for the travelling staff, whose levels
  the section lists in art. 71 c. 6 (pp. 93-94).

The worker hired in 2015 has 5 increments: at 3rd Super 1970.37 + 30.00 (EPA) +
123.95 = 2124.32, a 22nd 96.56 and a 26th 81.70; at C3 1971.61 + 50.00 + 123.95
= 2145.56, 97.53 and 82.52.  No quota deducts the EDR of 2021 (10.00
and 10.04); a month without any pay does.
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
from italian_payroll_engine.events import AbsenceEvent, WorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_D = Decimal
_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_LEVEL = {_STAFF: "3S", _TRAVEL: "C3"}


def _run(
    ccnl: str,
    month: int,
    *events: WorkEvent,
    legacy: bool | None,
    hired: date = date(2015, 1, 1),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            facts=PeriodFacts(events=events),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=_LEVEL[ccnl],
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
        )
    )


def _off(month: int, first: int, last: int, days: int) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, month, first),
        _D(8 * days),
        end_date=date(2026, month, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=True,
    )


@pytest.mark.parametrize(
    ("ccnl", "event", "one", "two"),
    [
        (_STAFF, _off(6, 9, 9, 1), "96.56", "81.70"),
        (_TRAVEL, _off(6, 9, 9, 1), "97.53", "82.52"),
        (_STAFF, _off(6, 1, 30, 26), "2134.32", "2134.32"),
        (_TRAVEL, _off(6, 1, 30, 26), "2155.60", "2155.60"),
        (_STAFF, _off(7, 1, 30, 26), "2027.76", "2042.62"),
        (_STAFF, _off(8, 3, 31, 25), "2124.32", "2042.62"),
        (_TRAVEL, _off(8, 3, 31, 25), "2145.56", "2063.04"),
    ],
)
def test_a_day_off_is_a_26th_in_section_two(
    ccnl: str, event: AbsenceEvent, one: str, two: str
) -> None:
    """The day, the whole month, and the months one payable day short.

    30 July left: 2124.32 less a 22nd, 2027.76, or a 26th, 2042.62.  From
    Monday 3 August only Saturday 1 is left, a payable day at 1/26 alone; at
    1/22 the holiday of Saturday 15 is paid by itself and keeps the EDR.
    """
    month = event.event_date.month
    section_one = _run(ccnl, month, event, legacy=False)
    section_two = _run(ccnl, month, event, legacy=True)

    assert section_one.unpaid_absence_deduction == _D(one)
    assert section_two.unpaid_absence_deduction == _D(two)


def test_the_decision_cites_the_clause_of_the_section() -> None:
    """Art. 73 c. 5 for a firm of Sezione seconda, art. 61 c. 3 for the others."""
    cited = {}
    for legacy in (False, True):
        result = _run(_STAFF, 6, _off(6, 9, 9, 1), legacy=legacy)
        (decision,) = [d for d in result.decisions if d.capability == "absence"]
        assert decision.source is not None
        cited[legacy] = decision.source.section
    assert cited == {
        False: "Art. 61 c. 3 (Sezione prima)",
        True: "Art. 73 c. 5 (Sezione seconda)",
    }


def test_a_month_of_hire_is_paid_by_the_days_of_the_section() -> None:
    """Hired on 15 June: 12 Mondays to Fridays of 22, 14 to Saturdays of 26.

    1970.37 + 30.00 + 10.00 = 2010.37: x 12 / 22 = 1096.57, x 14 / 26 =
    1082.51, each element rounded apart.
    """
    hired = date(2026, 6, 15)
    one, two = (
        _run(_STAFF, 6, legacy=legacy, hired=hired).period_gross
        for legacy in (False, True)
    )
    assert abs(one - _D("1096.57")) <= _D("0.01")
    assert abs(two - _D("1082.51")) <= _D("0.01")
