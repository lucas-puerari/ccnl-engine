"""A holiday on a Sunday in a work injury, by the weekly rest of the worker.

Turismo Federalberghi level 4, 1,695.69 a month, hurt on 26 October 2026 to 10
November.  Art. 127 c. 4 pays a holiday in the injury whole: the INAIL gives
1,695.69 / 172 x 40 / 6 x 60% x 14 / 12 for the 13th and 14th, or 46.01
a day. The employer adds 65.22 - 46.01 = 19.21. For a rest on Sunday that is
the 4th alone; for a rest on Monday, 1 November is a day of work too and the
employer adds 38.43, rounding the two-day INAIL share once.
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
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "rest", "top_up"),
    [
        ("turismo-federalberghi", "4", Weekday.SUNDAY, ["19.21"]),
        ("turismo-federalberghi", "4", Weekday.MONDAY, ["38.43"]),
        ("laterizi-industria-f021", "C", Weekday.MONDAY, ["67.26"]),
        # Art. 60: 8 x (1537.90 / 26) less 10 INAIL days at 60% of
        # 1537.90 / 169 x 40 / 6 x 14 / 12. No direct fund payment stated.
        ("sistemazioni-idraulico-forestali-operai", "O4", Weekday.MONDAY, ["48.53"]),
        ("alimentaristi-cooperative-e016", "6", Weekday.MONDAY, []),
    ],
    ids=[
        "rest-on-sunday",
        "rest-on-monday",
        "laterizi-net",
        "forest-full-top-up",
        "no-injury-clause",
    ],
)
def test_a_holiday_on_a_worked_sunday_is_paid_in_the_injury(
    ccnl_id: str, level: str, rest: Weekday, top_up: list[str]
) -> None:
    """November top-ups reflect the agreement and the weekly rest day."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 11),
            payment_date=date(2026, 11, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_rest_day=rest,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(WorkInjuryEvent(date(2026, 10, 26), date(2026, 11, 10)),)
            ),
        )
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0_intg")]
    assert paid == [Decimal(amount) for amount in top_up]
    if ccnl_id == "sistemazioni-idraulico-forestali-operai":
        (notice,) = (
            i for i in result.issues if i.code == "injury_direct_fund_unstated"
        )
        assert not notice.blocks
