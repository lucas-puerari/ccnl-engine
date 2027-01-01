"""Chimica art. 40 C: the injury top-up, full then half, by seniority.

"intera retribuzione netta per tre mesi e alla metà di essa per successivi
cinque mesi" up to three years of service, four and six up to six, five and
seven over; the injury is counted apart from the sickness ("non sono
cumulabili").  The months are of 30 days: 90 days in full and 150 at half
up to three years. The INAIL daily pay holds the twelfth of the 13th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)
_ITEMS = ("abs", "inail", "intg", "crnz")


def _lines(
    month: int, hired: date, last: date = date(2026, 12, 31)
) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="chimica-farmaceutica-federchimica",
                level_code="D1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), second_level_premium=True
            ),
            facts=PeriodFacts(events=(WorkInjuryEvent(date(2026, 1, 9), last),)),
        )
    )
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.rsplit("_", 1)[1] in _ITEMS
    }


def test_the_top_up_ends_after_the_half_pay() -> None:
    """Injured 9 January 2026, one year of service: band of 90 + 150 days.

    March is days 51-81, in full: a top-up.  September is days 235-264:
    the half pay ends on day 240 and INAIL pays 75% of the daily base from
    day 91, above half of the net pay: no top-up.  November, days 296-325,
    is past the 240 days: no top-up either.
    """
    march = _lines(3, _HIRED)
    assert march["intg"] > 0
    assert "intg" not in _lines(9, _HIRED)
    assert "intg" not in _lines(11, _HIRED)


def test_seven_years_of_service_keep_the_full_pay_longer() -> None:
    """Over six years: 150 days in full, so 1 to 8 May (days 112-119) is topped up.

    Six days of 107.90 are 647.39; INAIL, 2,360.26 / 175 x 40 / 6 x 13 / 12 =
    97.4076 a day, at 75% for eight days is 584.45, for 645.73 on the net basis:
    1.66.  With one year of service May is past day 90, at half: INAIL alone.
    """
    end = date(2026, 5, 8)
    assert _lines(5, date(2019, 1, 1), end)["intg"] == Decimal("1.66")
    assert "intg" not in _lines(5, _HIRED, end)
