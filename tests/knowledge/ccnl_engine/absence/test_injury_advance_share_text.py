"""The pay of a work injury in three CCNLs, and who pays the INAIL part.

- UNEBA (CCNL 2023-2025, PDF 5d70e03494dc), art. 69 (pp. 75-76): 90% of the pay to
  the 17th day, 100% to the 180th; 80% of the INAIL indemnity is advanced.
- AIOP-ARIS (CCNL 2020, PDF 183c5c0a01c9), art. 43 (pp. 59-60): the whole pay to
  the 365th day, within the net one; 60% of the pay is advanced.
- Autoferrotranvieri (CCNL 2015, PDF db379d5488a7), Accordi 19 September and 15
  November 2005 (pp. 69, 78-82): the pay of the sickness for the whole absence,
  INAIL grossed up, for a permanent worker.

A day is 1/26 of the monthly pay.  INAIL pays 60% of the monthly pay / monthly
hours x weekly hours / 6 for each calendar day from the fourth after the injury,
75% from the 91st; the weekly hours are 38, 36 and 39.  Injured on 4 March 2026
and absent to 13 March: three waiting days, five paid days, six days of INAIL.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.inputs import (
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
    from ccnl_engine.decision.models import CalculationDecision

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
    """Level 4, 1,493.89: a day 57.457; INAIL / 164 x 38 / 6 x 60% = 34.615.

    3 x 57.457 x 90% = 155.13; INAIL 207.69, of which 80% = 166.15 on the
    payslip and 41.54 from INAIL; 5 x 57.457 x 90% = 258.56 less 207.69: 50.87.
    """
    paid, decision, issues = _injury("uneba-uneba", "4")
    assert (paid["carenza"], paid["indemnity"]) == ("155.13", "207.69")
    assert paid["integration"] == "50.87"
    assert paid["indemnity_advanced"] == "yes"
    assert paid["indemnity_advanced_amount"] == "166.15"
    assert paid["indemnity_paid_by_insurer"] == "41.54"
    assert str(decision.amount) == "372.15"
    assert issues == []


@pytest.mark.census("uneba-uneba")
def test_uneba_from_the_18th_day_to_the_180th() -> None:
    """Injured on 2 March the 18th day is the 19th, on 9 January the 181st 8 July.

    March: 6-18 March 11 days at 90% = 568.83, 19-31 March 11 days = 632.03, less
    INAIL 899.98: 300.88.  July: 6 days 344.74 less 7 of INAIL 302.88: 41.86, and
    80% of those 302.88 is advanced, 242.30; INAIL pays the other 21 days.
    """
    march, *_ = _injury("uneba-uneba", "4", (date(2026, 3, 2), date(2026, 3, 31)))
    assert march["integration"] == "300.88"
    july, *_ = _injury("uneba-uneba", "4", (date(2026, 1, 9), date(2026, 7, 28)))
    assert july["integration"] == "41.86"
    assert (july["indemnity"], july["indemnity_advanced_amount"]) == (
        "1211.51",
        "242.30",
    )


@pytest.mark.census("sanita-privata-aiop-aris")
def test_aiop_aris() -> None:
    """Level C, 1,803.61: a day 69.37; the 60% INAIL pays is all advanced.

    INAIL 6 x 41.622 = 249.73; 346.85 less 249.73 / 0.9024 = 276.73: 70.12.
    """
    paid, _, issues = _injury("sanita-privata-aiop-aris", "C")
    assert (paid["carenza"], paid["indemnity"]) == ("208.11", "249.73")
    assert paid["integration"] == "70.12"
    assert paid["indemnity_advanced"] == "yes"
    assert "indemnity_paid_by_insurer" not in paid
    assert issues == []


@pytest.mark.census("sanita-privata-aiop-aris")
def test_aiop_aris_past_90_days() -> None:
    """9 January: 10 April is the 91st day, 75% of INAIL, 60 / 75 of it advanced.

    9 x 41.622 + 21 x 52.028 = 1,467.17 of INAIL; the employer advances 30 days
    at 60%, 1,248.65; 1,803.61 less 1,467.17 / 0.9024 = 1,625.79: 177.82.
    """
    paid, *_ = _injury(
        "sanita-privata-aiop-aris", "C", (date(2026, 1, 9), date(2026, 4, 30))
    )
    assert paid["indemnity"] == "1467.17"
    assert paid["indemnity_advanced_amount"] == "1248.65"
    assert paid["indemnity_paid_by_insurer"] == "218.52"
    assert paid["integration"] == "177.82"


@pytest.mark.census("sanita-privata-aiop-aris")
def test_aiop_aris_ends_on_the_365th_day() -> None:
    """Injured on 20 July 2025: the 365th day of absence is 19 July 2026.

    19 days of INAIL at 52.028 = 988.52, 0.80 of them 790.81; 16 days of pay
    1,109.91 less 988.52 / 0.9024 = 1,095.39: 14.52.  August: INAIL alone.
    """
    injury = date(2025, 7, 20)
    july, *_ = _injury("sanita-privata-aiop-aris", "C", (injury, date(2026, 7, 31)))
    assert july["indemnity_advanced_amount"] == "790.81"
    assert july["integration"] == "14.52"
    august, *_ = _injury("sanita-privata-aiop-aris", "C", (injury, date(2026, 8, 31)))
    assert (august["indemnity_advanced"], august["integration"]) == ("no", "0.00")


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_autoferrotranvieri() -> None:
    """Level 140, 1,597.65: a day 61.448; INAIL pays the worker.

    3 x 61.448 = 184.34; 5 x 61.448 = 307.24 less 191.72 / 0.9064 = 211.51: 95.73.
    """
    paid, decision, issues = _injury("autoferrotranvieri-internavigatori", "140")
    assert (paid["carenza"], paid["indemnity"]) == ("184.34", "191.72")
    assert paid["integration"] == "95.73"
    assert paid["indemnity_advanced"] == "no"
    assert "indemnity_paid_by_insurer" not in paid
    assert str(decision.amount) == "280.07"
    assert issues == ["injury_top_up_open"]


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_a_fixed_term_autoferrotranviere_has_the_law_alone() -> None:
    """The waiting days at 60%: 184.34 x 60% = 110.60, and no top-up."""
    paid, _, issues = _injury(
        "autoferrotranvieri-internavigatori", "140", contract=FixedTerm(renewals=0)
    )
    assert (paid["carenza"], paid["integration"]) == ("110.60", "0")
    assert issues == []
