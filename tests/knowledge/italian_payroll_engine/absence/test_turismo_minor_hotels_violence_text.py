"""The gender-violence leave in the minor hotels of Turismo Federalberghi.

Art. 177 bis c. 7 of the renewal of 5 July 2024 (PDF a84052fc9e30, p. 50), in
the general part the minor hotels share: on request the leave "sarà prorogato
di ulteriori tre mesi, con diritto al pagamento di una indennità
corrispondente all'ultima retribuzione".

A level 4 impiegata hired in 2025, March 2026: EUR 1,653.98 a month, 14
payments.  The INPS daily base is 1653.98 x 14 / 12 / 30 = 64.321444, a day
of pay 1653.98 / 26 = 63.614615.

- After 89.5 days, 2 and 3 March: INPS 0.5 x 64.321444 = 32.16, the employer
  1.5 x 63.614615 = 95.42, deduction 127.23.
- After 90 days, 2-6 March: 318.07 deducted and paid back by the employer.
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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import GenderViolenceLeaveEvent, InpsSicknessBase
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))


def _run(days: tuple[date, ...] = (), before: str = "0") -> PeriodResult:
    leave = GenderViolenceLeaveEvent(
        days=days or _WEEK,
        days_taken_before=Decimal(before),
        violence_base_pay=InpsSicknessBase(Decimal("1653.98"), Decimal(0)),
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi-alberghi-minori",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(leave,) if days else ()),
        )
    )


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def test_the_days_across_the_ninetieth_split_between_inps_and_the_employer() -> None:
    """Half a day is left to INPS, the other day and a half is the employer's."""
    result = _run(_WEEK[:2], "89.5")

    assert _items(result, "maternity_item") == [Decimal("32.16")]
    assert _items(result, "absence_integration_item") == [Decimal("95.42")]
    assert _items(result, "absence_deduction") == [Decimal("127.23")]


def test_the_three_months_added_are_paid_as_worked() -> None:
    """Past the 90 statutory days the net is that of a plain month."""
    leave = _run(_WEEK, "90")

    assert _items(leave, "maternity_item") == []
    assert _items(leave, "absence_deduction") == [Decimal("318.07")]
    assert _items(leave, "absence_integration_item") == [Decimal("318.07")]
    assert leave.period_net == _run().period_net


def test_a_day_past_the_six_months_is_refused() -> None:
    """90 statutory days and 90 of c. 7 taken: no one pays another day."""
    with pytest.raises(InvalidInputError, match="the 90 the CCNL adds"):
        _run(_WEEK[:1], "180")
