"""Commercio: the element of an omitted fund is of the retribuzione di fatto.

2026 text (PDF pages).  Art. 24 (pp. 49-50): the element for the Ente
Bilaterale "è di importo pari allo 0,30% di paga base e contingenza,
corrisposto per 14 mensilità e rientra nella retribuzione di fatto, di cui
all'art. 212"; the same words for Fondo EST, 16.00 (art. 106, p. 103), the
Qu.A.S., 37.00 (art. 107, p. 105), and Sanimpresa, 19.00 (art. 108, pp. 105-106).
On it are read the quotas of a day and of an hour (arts. 214 and 215: 26 and
168), the notice with the ratei of the extra months (art. 252), the 13th and the
14th, the leave left (art. 165).  The maggiorazioni of art. 152 are on the
normale retribuzione of art. 210, which does not hold it.

By hand, level 4 in March 2026: paga base 1,257.46 and contingenza 524.22,
1,781.68.  Without the Ente Bilaterale 1,781.68 x 0.30% = 5.345, 5.35.

- 16.00 in the notice of 30 days: 16 x 14 / 12 = 18.67; 3/12 of the 13th, 4.00;
  9/12 of the 14th, 12.00.
- 10 hours of overtime: 16 / 168 x 10 = 0.95, the 15% unchanged.
- Three waiting days of illness of art. 188 at 16 / 26: 1.85 more.
- November 2026, Ognissanti and 4 November on Sunday the 1st: 2 x 16 / 26 = 1.23.
- At 20 hours of 40, half: 8.00.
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
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    OvertimeEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("commercio-confcommercio")

_MARCH = PayrollRun.regular(2026, 3)
_NOVEMBER = PayrollRun.regular(2026, 11)
_HIRED = date(2018, 1, 1)
_END = date(2026, 3, 31)
_ENDED = EmploymentPeriod(
    _HIRED, _END, ended_by=TerminationCause.DISMISSAL, just_cause=False
)
_NOTICE = NoticeIndemnityEvent(_END)
_OVERTIME = OvertimeEvent(date(2026, 3, 10), Decimal(10))
_ILLNESS = SicknessEpisode("E1", date(2026, 3, 2), date(2026, 3, 4))
_PAID = frozenset({"ebt", "fondo_est", "quas"})


def _run(
    run: PayrollRun,
    omitted: str,
    *events: WorkEvent,
    period: EmploymentPeriod | None = None,
    level: str = "4",
    hours: int | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code=level,
                contract_type=Permanent(),
                employment_period=period,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=_PAID - {omitted},
                patron_saint_day="06-24",
            ),
            facts=PeriodFacts(events=events, work_province="IT-MI"),
        )
    )


def _paid(result: PeriodResult, code: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if code in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("fund", "level", "hours", "amount"),
    [
        ("ebt", "4", None, "5.35"),
        ("fondo_est", "4", None, "16.00"),
        ("fondo_est", "4", 20, "8.00"),
        ("quas", "Q", None, "37.00"),
    ],
    ids=["ebt", "fondo-est", "part-time", "quas"],
)
def test_the_element_is_paid_as_pay_of_the_month(
    fund: str, level: str, hours: int | None, amount: str
) -> None:
    """Paid once, on an allowance line, with a decision of the fund."""
    result = _run(_MARCH, fund, level=level, hours=hours)
    whole = _run(_MARCH, "none", level=level, hours=hours)

    assert _paid(result, f"allowance_{fund}_element") == Decimal(amount)
    assert result.period_gross - whole.period_gross == Decimal(amount)
    (decision,) = (d for d in result.decisions if d.inputs.get("fund") == fund)
    assert decision.reason_code == "alternative_element_paid"
    assert decision.amount == Decimal(amount)


def test_the_end_of_the_employment_holds_it() -> None:
    """The notice, the ratei and the leave left grow with it."""
    paid = _run(_MARCH, "fondo_est", _NOTICE, period=_ENDED)
    whole = _run(_MARCH, "none", _NOTICE, period=_ENDED)

    for line, more in (
        ("_evt0", "18.67"),
        ("extra_month_thirteenth", "4.00"),
        ("extra_month_fourteenth", "12.00"),
    ):
        assert _paid(paid, line) - _paid(whole, line) == Decimal(more)
    assert _paid(paid, "leave_") > _paid(whole, "leave_")


@pytest.mark.parametrize(
    ("run", "event", "line", "more"),
    [
        (_MARCH, _OVERTIME, "_evt0", "0.95"),
        (_MARCH, _ILLNESS, "_evt0_crnz", "1.85"),
        (_NOVEMBER, None, "sunday_holiday", "1.23"),
    ],
    ids=["overtime", "illness", "sunday-holiday"],
)
def test_the_quotas_of_the_month_hold_it(
    run: PayrollRun, event: WorkEvent | None, line: str, more: str
) -> None:
    """A quota of 168 or of 26 of the 16.00."""
    events = () if event is None else (event,)
    paid, whole = (_run(run, fund, *events) for fund in ("fondo_est", "none"))
    assert _paid(paid, line) - _paid(whole, line) == Decimal(more)
