"""ANASTE arts. 62 and 63: the sickness pay by the days of the calendar year.

CCNL 2026-2028, signed on 9 October 2026 (sha256 e02bac8a5fd3587d...), PDF pp.
60-61; in force from 1 January 2026 (art. 2 c. 1), declared.

- Art. 62 c. 1: "90% della retribuzione giornaliera per i primi 20 giorni
  complessivi", 100% "dal 21° giorno complessivo", over every illness (c. 2).
- C. 3: the first three days of each illness from the employer, "entro il limite
  massimo di 21 giorni complessivi di carenza per ciascun anno di calendario".
- Cc. 6-7: hospital stays with the days after, day hospital, life-saving and
  oncological therapies: 100%, out of the 21.
- C. 5: no top-up of a day INPS does not pay.
- Art. 63: 270 days in the three years before, those cases left out.

Level 4, March 2026: 1,562.10 / 26 = 60.0808 a day, Monday to Saturday.  INPS
pays 50% from the 4th day and 66.66% from the 21st, 20% in the hospital stay of
a worker without dependants.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.inputs import InpsBaseYtd, OpeningBalances, WorkerCategory
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.anaste_cases import anaste_run

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")

_KEYS = ("absence", "carenza_pay", "inps_indemnity", "employer_integration")
_MONDAY = date(2026, 3, 2)


def _ill(first: date, last: date, **facts: object) -> SicknessEpisode:
    return SicknessEpisode(f"S{first}", first, last, **facts)  # type: ignore[arg-type]


def _paid(episode: SicknessEpisode, *earlier: SicknessEpisode) -> tuple[str, ...]:
    """Return the absence, the waiting days, the INPS part and the top-up.

    Returns:
        The four amounts of the decision.
    """
    opening = PayrollEngine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2026, Decimal(0), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
            sickness_episodes=earlier,
            sickness_known_from=date(2023, 1, 1),
        )
    )
    result = anaste_run(episode, opening=opening, category=WorkerCategory.IMPIEGATO)
    decision = next(d for d in result.decisions if d.capability == "sickness")
    return tuple(str(decision.inputs[key]) for key in _KEYS)


def test_the_first_days_of_the_year_reach_ninety_per_cent() -> None:
    """Three days at 90%, 162.22; two at 90% less 50%, 48.06."""
    assert _paid(_ill(_MONDAY, date(2026, 3, 6))) == (
        "300.40",
        "162.22",
        "60.08",
        "48.06",
    )


def test_the_twenty_first_day_has_the_whole_pay() -> None:
    """The 20th is Saturday 21 March: fifteen days at 40%, 360.48.

    Monday 23 is whole: 60.08 less INPS 40.05 is 20.03 more.
    """
    assert _paid(_ill(_MONDAY, date(2026, 3, 21)))[3] == "360.48"
    assert _paid(_ill(_MONDAY, date(2026, 3, 23)))[3] == "380.51"


def test_the_days_of_an_earlier_illness_count() -> None:
    """Twenty days of January: the waiting days are whole, 180.24."""
    january = _ill(date(2026, 1, 5), date(2026, 1, 24))

    assert _paid(_ill(_MONDAY, date(2026, 3, 6)), january)[1:] == (
        "180.24",
        "60.08",
        "60.08",
    )


def test_the_waiting_days_past_the_twenty_one_of_the_year() -> None:
    """Seven illnesses of three days: the eighth has no waiting day paid.

    After six, 18 days: two at 90% and the 21st whole, 168.22.
    """
    before = tuple(
        _ill(day, day + timedelta(days=2))
        for day in (date(2026, 1, 5) + timedelta(days=7 * n) for n in range(7))
    )
    assert _paid(_ill(_MONDAY, date(2026, 3, 6)), *before)[1:] == (
        "0.00",
        "60.08",
        "60.08",
    )
    assert _paid(_ill(_MONDAY, date(2026, 3, 6)), *before[1:])[1] == "168.22"


def test_a_hospital_stay_is_paid_whole() -> None:
    """Three waiting days, 180.24, and two days whole, 120.16.

    INPS pays 20% on the fourth and 50% on the day of the discharge, 42.06: the
    employer the rest, the 18.02 INPS cuts included.
    """
    days = (_MONDAY, date(2026, 3, 6))
    stay = _ill(*days, hospital_stays=(days,), has_dependants=False)

    assert _paid(stay)[1:] == ("180.24", "42.06", "78.10")


def test_what_inps_denies_is_not_topped_up() -> None:
    """The waiting days alone, 162.22."""
    denied = _ill(_MONDAY, date(2026, 3, 6), inps_recognized=False)

    assert _paid(denied)[1:] == ("162.22", "0.00", "0.00")


@pytest.mark.parametrize(
    ("serious", "topped"), [(None, "0.00"), (True, "60.08")], ids=["ill", "serious"]
)
def test_the_job_is_kept_for_270_days(serious: bool | None, topped: str) -> None:
    """270 days to 27 February 2026: the 4th and 5th day have the INPS part alone.

    A life-saving therapy is out of the count: 60.08 to the whole of the two.
    """
    before = _ill(date(2025, 6, 3), date(2026, 2, 27), serious_illness=serious)
    now = _ill(date(2026, 3, 9), date(2026, 3, 13), serious_illness=serious)

    assert _paid(now, before)[3] == topped
