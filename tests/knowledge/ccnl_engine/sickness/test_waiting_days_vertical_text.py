"""The waiting days of a part time agreed on some days of the week.

Monday to Wednesday, 24 hours of 40, in June 2026.  A waiting day the CCNL does
not pay whole takes 1/26 off the pay, only if it was a day of work: a day
without work due has no pay to lose.

- FIPE and Ristorazione collettiva, art. 190 c. 3: the three days are paid whole
  "solo" past five days of illness, else nothing.
- Turismo art. 228 c. 5 and Federturismo: the first day is of the worker up to
  three days of illness.
- Terme art. 44 and Commercio art. 187: 66% from the third illness of the year,
  here after two in January and February.

From the fourth day INPS pays every day it counts, worked or not (circular 182
of 4 August 1997, par. 1), so an illness of a whole week does not move.
"""

from __future__ import annotations

from dataclasses import replace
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
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.events import SicknessEpisode
from ccnl_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

_HIRED = date(2020, 1, 1)
_FIPE = "pubblici-esercizi-fipe-angem"
_COLLETTIVA = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
_TURISMO = "turismo-federalberghi"
_FEDERTURISMO = "industria-turistica-federturismo"
_TERME = "aziende-termali-federterme"
_COMMERCIO = "commercio-confcommercio"
_LEVEL = {
    _FIPE: "3",
    _COLLETTIVA: "3",
    _TURISMO: "4",
    _FEDERTURISMO: "C1",
    _TERME: "3",
    _COMMERCIO: "5",
    "lavoro-domestico-convivente-orario-ridotto": "BS",
    "lavoro-domestico-convivente": "DS",
    "lavoro-domestico-non-convivente": "DS",
}
_ALL = tuple(c for c in _LEVEL if "domestico" not in c)
_SPANS = {
    "whole-week": (date(2026, 6, 8), date(2026, 6, 14)),
    "monday-wednesday": (date(2026, 6, 8), date(2026, 6, 10)),
    "wednesday-friday": (date(2026, 6, 10), date(2026, 6, 12)),
    "thursday-sunday": (date(2026, 6, 11), date(2026, 6, 14)),
    "thursday-friday": (date(2026, 6, 11), date(2026, 6, 12)),
}
#: Taken off and paid back, in the order of the spans.
_EXPECTED = {
    _FIPE: ("254.16 228.74", "127.08 0", "42.36 0", "0 0", "0 0"),
    _COLLETTIVA: ("248.13 223.32", "124.06 0", "41.35 0", "0 0", "0 0"),
    _TURISMO: (
        "243.94 206.86",
        "121.97 81.31",
        "121.97 81.31",
        "121.97 121.97",
        "40.66 40.66",
    ),
    _FEDERTURISMO: (
        "260.03 220.50",
        "130.02 86.68",
        "130.02 86.68",
        "130.02 130.02",
        "43.34 43.34",
    ),
    _TERME: ("243.23 188.35", "145.93 96.31", "48.65 32.11", "0 0", "0 0"),
    _COMMERCIO: ("235.19 159.45", "117.59 77.61", "39.20 25.87", "0 0", "0 0"),
}


def _episode(name: str, first: date, last: date) -> SicknessEpisode:
    return SicknessEpisode(
        name,
        first,
        last,
        hospital_stays=(),
        serious_illness=False,
        short_absence_exempt=False,
        excluded_comporto_days=(),
    )


def _run(
    ccnl: str,
    span: tuple[date, date],
    *,
    month: int = 6,
    full_time: int = 40,
    opening: PeriodState | None = None,
) -> PeriodResult:
    day = Decimal(full_time) / 5
    earlier = tuple(
        _episode(f"p{m}", date(2026, m, 5), date(2026, m, 9)) for m in (1, 2)
    )
    zero = PeriodState.zero()
    if ccnl in {_TERME, _COMMERCIO}:
        accrual = replace(zero.accrual, sickness_episodes=earlier)
        zero = replace(zero, accrual=accrual)
    domestic = "domestico" in ccnl
    paid_hours = ContributableHours((day * 13).quantize(Decimal(1)))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=_LEVEL[ccnl],
                contract_type=Permanent(),
                category=None if domestic else WorkerCategory.IMPIEGATO,
                roles=frozenset(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(day * 3),
                full_time_weekly_hours=WeeklyHours(Decimal(full_time)),
                full_time_week_days=None if domestic else 5,
                work_pattern=WorkPattern((day,) * 3 + (Decimal(0),) * 4),
            ),
            employer=EmployerProfile(headcount=Headcount(60)),
            facts=PeriodFacts(
                events=(_episode("e", *span),),
                contributable_hours=paid_hours if domestic else None,
            ),
            opening_state=opening or zero,
        )
    )


def _off_and_back(result: PeriodResult) -> tuple[Decimal, Decimal]:
    sick = [i for i in result.pay_items if "_evt0_" in i.item_id]
    off = sum((i.amount for i in sick if i.item_id.endswith("_abs")), Decimal(0))
    back = sum((i.amount for i in sick if not i.item_id.endswith("_abs")), Decimal(0))
    return off, back


@pytest.mark.parametrize(
    ("ccnl", "span", "expected"),
    [
        pytest.param(
            ccnl,
            span,
            amounts,
            id=f"{ccnl}-{span}",
            marks=pytest.mark.census(ccnl),
        )
        for ccnl in _ALL
        for span, amounts in zip(_SPANS, _EXPECTED[ccnl], strict=True)
    ],
)
def test_the_waiting_days_of_an_agreed_week(
    ccnl: str, span: str, expected: str
) -> None:
    """Off for the agreed days alone, and back at the rate of the CCNL."""
    off, back = (Decimal(x) for x in expected.split())
    assert _off_and_back(_run(ccnl, _SPANS[span])) == (off, back)


@pytest.mark.parametrize(
    ("ccnl", "full_time", "lost"),
    [
        ("lavoro-domestico-convivente-orario-ridotto", 30, "41.29"),
        ("lavoro-domestico-convivente", 54, "56.52"),
        ("lavoro-domestico-non-convivente", 40, "58.06"),
    ],
)
@pytest.mark.parametrize("span", ["monday-wednesday", "thursday-sunday"])
def test_domestic_work_counts_the_days_of_the_calendar(
    ccnl: str, full_time: int, lost: str, span: str
) -> None:
    """Thirtieths of the month: half of three days, worked or not."""
    off, back = _off_and_back(_run(ccnl, _SPANS[span], full_time=full_time))
    assert off - back == Decimal(lost)


@pytest.mark.census(_FIPE)
@pytest.mark.parametrize(
    ("first", "off", "given_back"),
    [
        pytest.param(27, "42.36", "42.36", id="from-wednesday"),
        pytest.param(28, "0", "0", id="from-thursday"),
    ],
)
def test_a_longer_certificate_gives_back_what_was_taken_off(
    first: int, off: str, given_back: str
) -> None:
    """Ill to 31 May, five days or less; then to 10 June: the waiting days are paid.

    Wednesday 27 May alone was taken off: 42.36 comes back, not 127.08.
    """
    start = date(2026, 5, first)
    may = _run(_FIPE, (start, date(2026, 5, 31)), month=5)
    waiting = [i for i in may.pay_items if i.item_id.endswith("_evt0_crnz")]
    taken, back = _off_and_back(may)
    assert waiting == []
    assert taken - back >= Decimal(off)
    june = _run(_FIPE, (start, date(2026, 6, 10)), opening=may.closing_state)
    extension = [i.amount for i in june.pay_items if "_crnz_extension" in i.item_id]
    assert sum(extension, Decimal(0)) == Decimal(given_back)
