"""The prolongation of the parental leave (artt. 33 and 34 c. 2 D.Lgs. 151/2001).

Metalmeccanico Federmeccanica C3 impiegato; the month before the leave paid
2,400.00 with 13 monthly payments a year, so a day is (2,400 + 200) / 30 =
86.666667.  The parent has used every indemnified month and earns 40,000,
above 2.5 times the trattamento minimo (19,885.13): art. 34 c. 3 pays the
whole of March nothing.  C. 2: "Per tutto il periodo di prolungamento del
congedo di cui all'articolo 33 è dovuta [...] un'indennità pari al 30 per
cento della retribuzione": 86.666667 x 30% x 31 = 806.00, no income asked.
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
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.parental.rules import allocate
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_USED = ParentalLeaveTaken(90, 90, 90)
_NOTICE = "parental_prolongation_unstated"


def _leave(
    *,
    prolonged: bool | None = None,
    income: Decimal | None = Decimal(40000),
    taken: ParentalLeaveTaken = _USED,
    topped_up: int | None = None,
) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        date(2026, 3, 1),
        date(2026, 3, 31),
        date(2022, 6, 1),
        taken,
        date(2022, 9, 1),
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        individual_income=income,
        topped_up_days_before=topped_up,
        prolonged=prolonged,
    )


def _run(
    leave: ParentalLeaveEvent,
    ccnl_id: str = "metalmeccanico-federmeccanica",
    level_code: str = "C3",
) -> PeriodResult:
    hired = date(2024, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level_code,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(leave,)),
        )
    )


def _paid(result: PeriodResult, kind: str = "maternity_item") -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


@pytest.mark.parametrize("income", [Decimal(40000), None])
def test_the_prolongation_is_paid_at_any_income(income: Decimal | None) -> None:
    """806.00 for the month, with no fact asked for."""
    result = _run(_leave(prolonged=True, income=income))

    assert _paid(result) == Decimal("806.00")
    assert not _codes(result) & {_NOTICE, "parental_income_unknown"}


def test_the_prolongation_consumes_no_counter() -> None:
    """With every counter free the days stay at 30%, not at 80%."""
    rates = load_insured_absence_rates().parental
    days = allocate(_leave(prolonged=True, taken=ParentalLeaveTaken(0, 0, 0)), rates)

    assert list(days.rates) == [date(2026, 3, d) for d in range(1, 32)]
    assert set(days.rates.values()) == {Decimal("0.30")}
    assert (days.split, days.cohort_unknown) == (set(), False)


def test_unpaid_days_name_the_prolongation() -> None:
    """Income stated and too high: nothing paid, a notice that does not block."""
    result = _run(_leave())

    assert _paid(result) == 0
    (issue,) = (i for i in result.issues if i.code == _NOTICE)
    assert (issue.capability, issue.fact) == ("parental_leave", "prolonged")
    assert (issue.status, issue.blocks) == (CalculationStatus.PROVISIONAL, False)
    assert "ParentalLeaveEvent.prolonged" in issue.message


@pytest.mark.parametrize(
    "leave",
    [
        _leave(prolonged=False),
        _leave(income=Decimal(10000)),
        _leave(taken=ParentalLeaveTaken(0, 0, 0)),
    ],
    ids=["ruled-out", "paid-by-the-income", "indemnified-months"],
)
def test_no_notice_without_a_doubt(leave: ParentalLeaveEvent) -> None:
    """The fact is ruled out, or every day is paid."""
    assert _NOTICE not in _codes(_run(leave))


def test_an_unknown_income_is_asked_for_first() -> None:
    """The missing income blocks and its message names the prolongation too."""
    result = _run(_leave(income=None))

    (issue,) = (i for i in result.issues if i.code == "parental_income_unknown")
    assert "prolonged" in issue.message
    assert _NOTICE not in _codes(result)


@pytest.mark.parametrize("topped_up", [0, None])
def test_the_top_up_of_the_first_days_is_not_paid(topped_up: int | None) -> None:
    """Autorimesse tops up the first 30 days of the leave, never these.

    Fourteen monthly payments: 2,400 x 14 / 12 / 30 x 30% x 31 = 868.00.
    """
    leave = _leave(prolonged=True, topped_up=topped_up)

    result = _run(leave, "autorimesse-ic35", "C4")

    assert _paid(result) == Decimal("868.00")
    assert _paid(result, "absence_integration_item") == 0
    assert "parental_top_up_history_unknown" not in _codes(result)
