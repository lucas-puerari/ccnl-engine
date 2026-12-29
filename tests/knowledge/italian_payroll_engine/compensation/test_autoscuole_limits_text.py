"""Autoscuole UNASCA: the limits a run only notices.

CCNL of 28 February 2023, read on the page images.

- Art. 41 c. 15 (p. 44): a probation of a third of the planned term.  Six
  months from 1 January 2026: two months, to 28 February.
- Art. 42 c. 17 (p. 46): supplementary hours within 30% of the agreed hours of
  the year; c. 23 (p. 47): elastic hours within 20%, in a vertical or mixed
  part time.  Of 1000 agreed hours, 300 and 200.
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
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind, WorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkPattern,
)

_VERTICAL = WorkPattern((Decimal(8), Decimal(8), Decimal(4), *(Decimal(0),) * 4))


def _codes(
    *events: WorkEvent,
    contract: Permanent | FixedTerm,
    period: EmploymentPeriod,
    pattern: WorkPattern | None = None,
) -> list[str]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 2),
            payment_date=date(2026, 2, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                contract_type=contract,
                employment_period=period,
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                work_pattern=pattern,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
        )
    )
    limits = {
        "fixed_term_probation_too_long",
        "supplementary_annual_limit_passed",
        "elastic_annual_limit_passed",
    }
    found = [i for i in result.issues if i.code in limits]
    assert not any(i.blocks for i in found)
    return [i.code for i in found]


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("until", "codes"),
    [
        (date(2026, 2, 28), []),
        (date(2026, 3, 1), ["fixed_term_probation_too_long"]),
    ],
    ids=["within", "past"],
)
def test_a_probation_past_a_third_of_the_term(until: date, codes: list[str]) -> None:
    """Two months of a term of six; the day after is noticed."""
    period = EmploymentPeriod(date(2026, 1, 1), probation_until=until)
    assert _codes(contract=FixedTerm(planned_months=6), period=period) == codes


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("kind", "before", "codes"),
    [
        (OvertimeKind.SUPPLEMENTARY, 298, []),
        (OvertimeKind.SUPPLEMENTARY, 299, ["supplementary_annual_limit_passed"]),
        (OvertimeKind.ELASTIC_INCREASE, 198, []),
        (OvertimeKind.ELASTIC_INCREASE, 199, ["elastic_annual_limit_passed"]),
    ],
    ids=[
        "supplementary-within",
        "supplementary-past",
        "elastic-within",
        "elastic-past",
    ],
)
def test_the_yearly_limits_of_a_part_time(
    kind: OvertimeKind, before: int, codes: list[str]
) -> None:
    """Two hours that reach the limit, and two that pass it by one."""
    event = OvertimeEvent(
        date(2026, 2, 10),
        Decimal(2),
        kind=kind,
        yearly_overtime_hours_before=Decimal(before),
        agreed_annual_hours=Decimal(1000),
    )
    found = _codes(
        event,
        contract=Permanent(),
        period=EmploymentPeriod(date(2025, 1, 2)),
        pattern=_VERTICAL,
    )
    assert found == codes
