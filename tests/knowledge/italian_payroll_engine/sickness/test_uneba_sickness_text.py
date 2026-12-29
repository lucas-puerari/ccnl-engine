"""UNEBA art. 69, the sickness pay (signed text, PDF 5d70e03494dc, pp. 75-76).

"una integrazione dell'indennità a carico dell'INPS [...] in modo da raggiungere
complessivamente [...] il 90% della normale retribuzione per i giorni dal 1° al
17°; il 100% della normale retribuzione per i giorni dal 18° in poi".

Level 4, March 2026: 1,493.89 / 26 = 57.4573 a day, Monday to Saturday.  INPS pays
50% from the 4th day and two thirds from the 21st.  Illness from Monday 2 March.

"Le indennità a carico delle Istituzioni non sono dovute se l'INPS non corrisponde
per qualsiasi motivo": a day INPS denies has no top-up, and the top-up of an illness
over two years goes on in the 180 days INPS pays in the second.  From 1 October 2025
the 180th day of 2026 is 29 June: April is 26 days, 1,493.89, INPS
66.66% of them, 995.83.
"""

from __future__ import annotations

from datetime import date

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
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)

_KEYS = ("absence", "carenza_pay", "inps_indemnity", "employer_integration")


def _sick(
    until: date,
    since: date = date(2026, 3, 2),
    month: int = 3,
    *,
    recognised: bool = True,
) -> tuple[str, ...]:
    """Pay a month of 2026 with an illness, by default March from the 2nd.

    Returns:
        The absence, the waiting days, the INPS part and the top-up.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="uneba-uneba",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(SicknessEpisode("s", since, until, inps_recognized=recognised),)
            ),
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


@pytest.mark.census("uneba-uneba")
def test_what_inps_denies_is_not_topped_up() -> None:
    """The waiting days alone, 155.13."""
    paid = _sick(date(2026, 3, 6), recognised=False)[1:]

    assert paid == ("155.13", "0.00", "0.00")


@pytest.mark.census("uneba-uneba")
@pytest.mark.parametrize(("month", "topped"), [(4, "498.06"), (7, "0.00")])
def test_the_top_up_follows_inps_over_two_years(month: int, topped: str) -> None:
    """April is paid whole; July is past the 180 days of 2026."""
    paid = _sick(date(2026, 7, 31), date(2025, 10, 1), month)

    assert paid[3] == topped
