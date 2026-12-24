"""UNEBA art. 69, the sickness pay (signed text, PDF 5d70e03494dc, pp. 75-76).

"una integrazione dell'indennità a carico dell'INPS [...] in modo da raggiungere
complessivamente [...] il 90% della normale retribuzione per i giorni dal 1° al
17°; il 100% della normale retribuzione per i giorni dal 18° in poi".

Level 4, March 2026: 1,493.89 / 26 = 57.4573 a day, Monday to Saturday.  INPS pays
50% from the 4th day and two thirds from the 21st.  Illness from Monday 2 March.
"""

from __future__ import annotations

from datetime import date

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
from ccnl_engine.events import SicknessEpisode
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)

_KEYS = ("absence", "carenza_pay", "inps_indemnity", "employer_integration")


def _sick(until: date) -> tuple[str, ...]:
    """Pay March 2026 with an illness from the 2nd.

    Returns:
        The absence, the waiting days, the INPS part and the top-up.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="uneba-uneba",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(SicknessEpisode("s", date(2026, 3, 2), until),)),
        )
    )
    decision = next(d for d in result.decisions if d.capability == "sickness")
    return tuple(str(decision.inputs[key]) for key in _KEYS)


@pytest.mark.census("uneba-uneba")
def test_days_one_to_seventeen_reach_ninety_per_cent() -> None:
    """Three days at 90% 155.13; two days at 90% less 50%: 45.97."""
    assert _sick(date(2026, 3, 6)) == ("287.29", "155.13", "57.46", "45.97")


@pytest.mark.census("uneba-uneba")
def test_the_eighteenth_day_reaches_the_whole_pay() -> None:
    """The 17th day is Wednesday 18 March, the 18th Thursday 19.

    Twelve days are 861.86 - 172.37 = 689.49: 90% is 620.54, INPS pays 344.75,
    the top-up is 275.79.  The 19th adds 57.46 less INPS 28.73: 304.52.
    """
    assert _sick(date(2026, 3, 18))[3] == "275.79"
    assert _sick(date(2026, 3, 19))[3] == "304.52"
