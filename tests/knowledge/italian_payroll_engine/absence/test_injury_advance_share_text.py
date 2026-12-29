"""The pay of a work injury in three CCNLs, and who pays the INAIL part.

- UNEBA (CCNL 2023-2025, PDF 5d70e03494dc), art. 69 (pp. 75-76): 90% of the pay to
  the 17th day, 100% to the 180th; 80% of the INAIL indemnity is advanced.
- AIOP-ARIS (CCNL 2020, PDF 183c5c0a01c9), art. 43 (pp. 59-60): the whole pay to
  the 365th day, within the net one; 60% of the pay is advanced.
- Autoferrotranvieri (CCNL 2015, PDF db379d5488a7), Accordi 19 September and 15
  November 2005 (pp. 69, 78-82): the pay of the sickness for the whole absence,
  INAIL grossed up, for a permanent worker.

A day is 1/26 of the monthly pay.  INAIL pays 60% of the monthly pay / monthly
hours x weekly hours / 6 x (12 + n) / 12 for each calendar day from the
fourth after the injury, 75% from the 91st; n is the CCNL's extra months
(2 for UNEBA and Autoferrotranvieri, 1 for AIOP-ARIS).  The weekly hours
are 38, 36 and 39.  Injured on 4 March 2026
and absent to 13 March: three waiting days, five paid days, six days of INAIL.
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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_HIRED = date(2025, 1, 1)
_HOURS = {
    "uneba-uneba": WeeklyHours(Decimal(38)),
    "sanita-privata-aiop-aris": WeeklyHours(Decimal(36)),
    "autoferrotranvieri-internavigatori": WeeklyHours(Decimal(39)),
}
_MARCH = (date(2026, 3, 4), date(2026, 3, 13))


def _injury(
    ccnl_id: str,
    level: str,
    days: tuple[date, date] = _MARCH,
    *,
    contract: Permanent | FixedTerm | None = None,
) -> tuple[dict[str, str], CalculationDecision, list[str]]:
    """Run the month the injury ends in.

    Returns:
        The amounts of the injury, its decision and the codes of its issues.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, days[1].month),
            payment_date=date(2026, days[1].month, 27),
            facts=PeriodFacts(events=(WorkInjuryEvent(*days),)),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=WorkerCategory.OPERAIO,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                weekly_hours=_HOURS[ccnl_id],
                full_time_weekly_hours=_HOURS[ccnl_id],
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    paid = {key: str(value) for key, value in decision.inputs.items()}
    issues = [i.code for i in result.issues if i.capability == "workplace_injury"]
    return paid, decision, issues


@pytest.mark.census("uneba-uneba")
def test_uneba() -> None:
    """Level 4, 1,493.89: a day 57.457; INAIL / 164 x 38 / 6 x 60% x 14 / 12 = 40.384.

    3 x 57.457 x 90% = 155.13; INAIL 242.30, of which 80% = 193.84 on the
    payslip and 48.46 from INAIL; 5 x 57.457 x 90% = 258.56 less 242.30: 16.26.
    """
    paid, decision, issues = _injury("uneba-uneba", "4")
    assert (paid["carenza"], paid["indemnity"]) == ("155.13", "242.30")
    assert paid["integration"] == "16.26"
    assert paid["indemnity_advanced"] == "yes"
    assert paid["indemnity_advanced_amount"] == "193.84"
    assert paid["indemnity_paid_by_insurer"] == "48.46"
    assert str(decision.amount) == "365.23"
    assert issues == []


@pytest.mark.census("uneba-uneba")
def test_uneba_from_the_18th_day_to_the_180th() -> None:
    """Injured on 2 March the 18th day is the 19th, on 9 January the 181st 8 July.

    March: 6-18 March 11 days at 90% = 568.83, 19-31 March 11 days = 632.03, less
    INAIL 1,049.97: 150.89.  July: 6 days 344.74 less 7 of INAIL 353.36:
    no top-up; 80% of those 353.36 is advanced, 282.69; INAIL pays the
    other 21 days.
    """
    march, *_ = _injury("uneba-uneba", "4", (date(2026, 3, 2), date(2026, 3, 31)))
    assert march["integration"] == "150.89"
    july, *_ = _injury("uneba-uneba", "4", (date(2026, 1, 9), date(2026, 7, 28)))
    assert july["integration"] == "0.00"
    assert (july["indemnity"], july["indemnity_advanced_amount"]) == (
        "1413.43",
        "282.69",
    )


@pytest.mark.census("sanita-privata-aiop-aris")
def test_aiop_aris() -> None:
    """Level C, 1,803.61: a day 69.37; the 60% INAIL pays is all advanced.

    INAIL 6 x 45.09025 = 270.54; 346.85 less 270.54 / 0.902433 = 47.06.
    """
    paid, _, issues = _injury("sanita-privata-aiop-aris", "C")
    assert (paid["carenza"], paid["indemnity"]) == ("208.11", "270.54")
    assert paid["integration"] == "47.06"
    assert paid["indemnity_advanced"] == "yes"
    assert "indemnity_paid_by_insurer" not in paid
    assert issues == []


@pytest.mark.census("sanita-privata-aiop-aris")
def test_aiop_aris_past_90_days() -> None:
    """9 January: 10 April is the 91st day, 75% of INAIL, 60 / 75 of it advanced.

    9 x 45.09025 + 21 x 56.3628125 = 1,589.43 of INAIL; the employer advances
    30 days at 60%, 1,352.71; 1,803.61 less 1,589.43 / 0.9024 = 42.34, the rate
    not rounded: 9.75667%.
    """
    paid, *_ = _injury(
        "sanita-privata-aiop-aris", "C", (date(2026, 1, 9), date(2026, 4, 30))
    )
    assert paid["indemnity"] == "1589.43"
    assert paid["indemnity_advanced_amount"] == "1352.71"
    assert paid["indemnity_paid_by_insurer"] == "236.72"
    assert paid["integration"] == "42.34"


@pytest.mark.census("sanita-privata-aiop-aris")
def test_aiop_aris_ends_on_the_365th_day() -> None:
    """Injured on 20 July 2025: the 365th day of absence is 19 July 2026.

    19 days of INAIL at 56.3628125 = 1,070.89, 0.80 of them 856.71;
    16 days of pay 1,109.91 less 1,070.89 / 0.9024: no top-up.
    August: INAIL alone.
    """
    injury = date(2025, 7, 20)
    july, *_ = _injury("sanita-privata-aiop-aris", "C", (injury, date(2026, 7, 31)))
    assert july["indemnity_advanced_amount"] == "856.71"
    assert july["integration"] == "0.00"
    august, *_ = _injury("sanita-privata-aiop-aris", "C", (injury, date(2026, 8, 31)))
    assert (august["indemnity_advanced"], august["integration"]) == ("no", "0.00")


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_autoferrotranvieri() -> None:
    """Level 140, 1,597.65: a day 61.448; INAIL pays the worker.

    INAIL: 1,597.65 / 195 x 39 / 6 x 60% x 6 x 14 / 12 = 223.67.
    3 x 61.448 = 184.34; 5 x 61.448 = 307.24 less 223.67 / 0.9064
    = 246.77: 60.48, not rounded.
    """
    paid, decision, issues = _injury("autoferrotranvieri-internavigatori", "140")
    assert (paid["carenza"], paid["indemnity"]) == ("184.34", "223.67")
    assert paid["integration"] == "60.48"
    assert paid["indemnity_advanced"] == "no"
    assert "indemnity_paid_by_insurer" not in paid
    assert str(decision.amount) == "244.82"
    assert issues == ["injury_top_up_open"]


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_a_fixed_term_autoferrotranviere_has_the_law_alone() -> None:
    """The waiting days at 60%: 184.34 x 60% = 110.60, and no top-up."""
    paid, _, issues = _injury(
        "autoferrotranvieri-internavigatori", "140", contract=FixedTerm(renewals=0)
    )
    assert (paid["carenza"], paid["integration"]) == ("110.60", "0")
    assert issues == []
