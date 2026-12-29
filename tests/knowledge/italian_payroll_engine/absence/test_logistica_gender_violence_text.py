"""Logistica art. 48 cc. 5-9, the leave of the victims of gender violence.

Testo unico of 25 September 2025 (PDF 99d743d09249), p. 63: "ai sensi
dell'art. 24 del D. Lgs. n. 80 del 2015 [...] l'astensione dal lavoro per
motivi connessi al percorso di protezione per un periodo massimo di cinque
mesi"; c. 7: "Il periodo di congedo, retribuito con un'indennità
corrispondente all'ultima retribuzione (con riferimento alle voci fisse e
continuative)".

The law gives three months, 90 working days INPS pays through the employer
(INPS circ. 65/2016 par. 1).  The two months more are 60 working days on the
same measure, paid by the employer at 100%.

Level 3, March 2026: 1,956.54 a month, the EDR of 2021 (9.70) out of the
daily quota.  Five days at 1/22, element by element: 1,916.84 x 5/22 = 435.65
and 30.00 x 5/22 = 6.82, 442.47.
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
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_LOGISTICA = "logistica-trasporto-confetra"

_HIRED = date(2025, 1, 1)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))


def _run(*events: WorkEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_LOGISTICA,
                roles=frozenset(),
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _leave(before: int, days: tuple[date, ...] = _WEEK) -> GenderViolenceLeaveEvent:
    return GenderViolenceLeaveEvent(
        days=days,
        days_taken_before=Decimal(before),
        violence_base_pay=InpsSicknessBase(Decimal("1956.54"), Decimal(0)),
    )


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_fourth_and_fifth_month_are_paid_as_worked() -> None:
    """Past the 90 days: 442.47 deducted and paid back by the employer."""
    leave = _run(_leave(90))

    assert _items(leave, "absence_deduction") == [Decimal("442.47")]
    assert _items(leave, "absence_integration_item") == [Decimal("442.47")]
    assert _items(leave, "maternity_item") == []
    assert leave.period_net == _run().period_net


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_first_three_months_are_of_inps() -> None:
    """Within the 90 days: no pay of the employer, the indemnity advanced."""
    leave = _run(_leave(0))

    assert _items(leave, "absence_integration_item") == []
    assert len(_items(leave, "maternity_item")) == 1


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_leave_ends_with_the_fifth_month() -> None:
    """150 days: the last five are paid, one more is refused."""
    assert _items(_run(_leave(145)), "absence_integration_item") == [Decimal("442.47")]
    with pytest.raises(InvalidInputError, match="the 60 the CCNL adds"):
        _run(_leave(150, _WEEK[:1]))
