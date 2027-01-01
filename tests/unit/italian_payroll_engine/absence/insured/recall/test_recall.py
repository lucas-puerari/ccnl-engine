"""A recall to arms on a Commercio level 4 worker, 2026.

Level 4, hired in 2025: 1257.46 + 524.22 = 1781.68 a month, 14 payments.
The run deducts the recall days at 1/26 of each element, Mondays to
Saturdays (art. 182 and the daily quota of art. 214): five days are 342.63,
fourteen 959.36, thirteen 890.84, a whole month 1781.68.

INPS pays the impiegati of the commerce directly, so their payslip carries
the deduction alone.  To an operaio the employer advances the indemnity
(L. 653/1940 art. 1): the pay of the days with 1/12 of each extra month,
x 14/12, for the first two months; after them the part above the military
treatment, the monthly pay being 1781.68 x 14/12 = 2078.626667.

- Five days in March, operaio: 342.63 x 14/12 = 399.735 -> 399.74.
- 2 January to 31 March, military pay 1000: the whole pay runs to 1 March
  (a Sunday, no pay); 2-31 March are 1781.68 x (2078.626667 - 1000) /
  2078.626667 x 14/12 = 1078.63.
- 16 March to 15 April: March 959.36 x 14/12 = 1119.25, April 890.84 x
  14/12 = 1039.31, all within the two months.
- Two months used in the year: 342.63 x 1078.626667 / 2078.626667 x 14/12
  = 207.43.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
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
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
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

pytestmark = pytest.mark.legal_scenario

_HIRED = date(2025, 1, 1)
_WEEK = MilitaryRecallEvent(date(2026, 3, 2), date(2026, 3, 6))


def _run(
    *events: WorkEvent,
    category: WorkerCategory | None = WorkerCategory.IMPIEGATO,
    month: int = 3,
    level: str = "4",
    engine: PayrollEngine | None = None,
) -> PeriodResult:
    return (engine or PayrollEngine.bundled()).calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code=level,
                category=category,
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


def test_two_recalls_sharing_a_day_are_refused() -> None:
    """A day in two recalls would be deducted and paid twice."""
    other = MilitaryRecallEvent(date(2026, 3, 6), date(2026, 3, 10))
    with pytest.raises(InvalidInputError, match="are in another such event"):
        _run(_WEEK, other)


def test_the_same_recall_twice_in_one_run_is_refused() -> None:
    """Two equal copies in one run."""
    with pytest.raises(InvalidInputError, match="is stated twice in one run"):
        _run(_WEEK, _WEEK)


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        (
            {"started_on": date(2026, 3, 6), "ended_on": date(2026, 3, 2)},
            "MilitaryRecallEvent.ended_on",
        ),
        (
            {"started_on": "2026-03-02", "ended_on": date(2026, 3, 6)},
            "MilitaryRecallEvent.started_on",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": date(2026, 3, 6),
                "military_pay": Decimal(-1),
            },
            "MilitaryRecallEvent.military_pay",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": date(2026, 3, 6),
                "full_pay_months_used": 3,
            },
            "MilitaryRecallEvent.full_pay_months_used",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": datetime(2026, 3, 6, tzinfo=UTC),
            },
            "MilitaryRecallEvent.ended_on",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": date(2026, 3, 6),
                "full_pay_months_used": -1,
            },
            "MilitaryRecallEvent.full_pay_months_used",
        ),
        (
            {
                "started_on": date(2026, 3, 2),
                "ended_on": date(2026, 3, 6),
                "full_pay_months_used": True,
            },
            "MilitaryRecallEvent.full_pay_months_used",
        ),
    ],
    ids=[
        "ends_before",
        "not_a_date",
        "negative_pay",
        "three_months",
        "datetime_end",
        "negative_months",
        "bool_months",
    ],
)
def test_an_invalid_recall_is_rejected(kwargs: dict[str, object], field: str) -> None:
    """Days in order, a non-negative military pay, at most two months used."""
    with pytest.raises(InvalidInputError) as raised:
        MilitaryRecallEvent(**kwargs)  # type: ignore[arg-type]
    assert (raised.value.code, raised.value.field, raised.value.feature) == (
        "invalid_input",
        field,
        "military_recall",
    )


def test_the_recall_spans_its_days() -> None:
    """The run takes the days in common with its month."""
    assert _WEEK.event_date == date(2026, 3, 2)
    assert _WEEK.within(date(2026, 3, 4), date(2026, 3, 31)) == (
        date(2026, 3, 4),
        date(2026, 3, 6),
    )
    assert _WEEK.within(date(2026, 4, 1), date(2026, 4, 30)) is None
    assert (_WEEK.military_pay, _WEEK.full_pay_months_used) == (None, 0)
    day = date(2026, 3, 6)
    assert _WEEK.within(day, date(2026, 3, 10)) == (day, day)
    assert _WEEK.within(date(2026, 2, 28), date(2026, 3, 4)) == (
        date(2026, 3, 2),
        date(2026, 3, 4),
    )
    one = MilitaryRecallEvent(day, day, military_pay=Decimal(0), full_pay_months_used=2)
    assert (one.event_date, one.military_pay, one.full_pay_months_used) == (
        day,
        Decimal(0),
        2,
    )
    assert one.within(day, day) == (day, day)
