"""The waiting days of a part time agreed on some days of the week.

Monday to Wednesday, 24 hours of 40, in June 2026.  A waiting day the CCNL does
not pay whole takes 1/26 off the pay, only if it was a day of work: a day
without work due has no pay to lose.

- FIPE and Ristorazione collettiva, art. 190 c. 3: the three days are paid whole
  "solo" past five days of illness, else nothing.
- Turismo art. 228 c. 5 and Federturismo: the first day is of the worker up to
  three days of illness.
- Terme art. 44 and Commercio art. 187: 66% in the third illness of the year;
  in Terme a contract of up to four months has nothing for the first two days and
  half for the third.  Commercio art. 54: 60% to the apprentice from the first.
  Confesercenti art. 191 and DMO art. 170 say the same as Commercio.
- Federmeccanica, Sez. Quarta Titolo VI art. 2: 66% in the fourth illness of up to
  five days of the year.  Logistica art. 63: 75% in the fourth illness.
- Autoscuole art. 23 D: half pay after the months of whole pay.

Where the CCNL pays the other waiting days whole (Turismo and Federturismo), the
illness of the three days of work takes the whole week off and pays it back: the
worker still loses 1/26 (D.Lgs. 81/2015 art. 7 c. 2).

From the fourth day INPS pays every day it counts, worked or not (circular 182
of 4 August 1997, par. 1), so an illness of a whole week does not move.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2020, 1, 1)
_FIPE = "pubblici-esercizi-fipe-angem"
_SPANS = {
    "whole-week": (date(2026, 6, 8), date(2026, 6, 14)),
    "monday-wednesday": (date(2026, 6, 8), date(2026, 6, 10)),
    "wednesday-friday": (date(2026, 6, 10), date(2026, 6, 12)),
    "thursday-sunday": (date(2026, 6, 11), date(2026, 6, 14)),
    "thursday-friday": (date(2026, 6, 11), date(2026, 6, 12)),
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


def _in_january(count: int) -> tuple[SicknessEpisode, ...]:
    """Return ``count`` illnesses of four days, one a week from 5 January.

    Returns:
        The episodes, oldest first.
    """
    return tuple(
        _episode(f"p{n}", date(2026, 1, 5 + 7 * n), date(2026, 1, 8 + 7 * n))
        for n in range(count)
    )


@dataclass(frozen=True)
class _Work:
    """An employment of three days of eight hours, and its earlier illnesses."""

    ccnl: str
    level: str
    earlier: tuple[SicknessEpisode, ...] = ()
    contract: Permanent | FixedTerm | Apprentice = field(default_factory=Permanent)
    subsector: str | None = None
    full_time: int = 40
    domestic: bool = False


#: The work, then what is taken off and paid back in the order of the spans.
_CASES = {
    _FIPE: (
        _Work(_FIPE, "3"),
        ("254.16 228.74", "127.08 0", "42.36 0", "0 0", "0 0"),
    ),
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva": (
        _Work("pubblici-esercizi-fipe-angem-ristorazione-collettiva", "3"),
        ("248.13 223.32", "124.06 0", "41.35 0", "0 0", "0 0"),
    ),
    "turismo-federalberghi": (
        _Work("turismo-federalberghi", "4"),
        (
            "243.94 206.86",
            "243.94 203.28",
            "121.97 81.31",
            "121.97 121.97",
            "40.66 40.66",
        ),
    ),
    "industria-turistica-federturismo": (
        _Work("industria-turistica-federturismo", "C1"),
        (
            "260.03 220.50",
            "260.03 216.69",
            "130.02 86.68",
            "130.02 130.02",
            "43.34 43.34",
        ),
    ),
    "industria-turistica-federturismo-pubblici-esercizi": (
        _Work("industria-turistica-federturismo", "C1", subsector="pubblici_esercizi"),
        ("260.03 234.03", "130.02 0", "43.34 0", "0 0", "0 0"),
    ),
    "aziende-termali-federterme": (
        _Work("aziende-termali-federterme", "3", _in_january(2)),
        ("243.23 188.35", "145.93 96.31", "48.65 32.11", "0 0", "0 0"),
    ),
    "aziende-termali-federterme-four-months": (
        _Work(
            "aziende-termali-federterme",
            "3",
            _in_january(2),
            contract=FixedTerm(planned_months=4),
        ),
        ("243.23 116.36", "145.93 24.32", "48.65 0", "0 0", "0 0"),
    ),
    "commercio-confcommercio": (
        _Work("commercio-confcommercio", "5", _in_january(2)),
        ("235.19 159.45", "117.59 77.61", "39.20 25.87", "0 0", "0 0"),
    ),
    "commercio-confcommercio-apprentice": (
        _Work("commercio-confcommercio", "5", contract=Apprentice(6)),
        ("198.68 109.27", "99.34 59.60", "33.11 19.87", "0 0", "0 0"),
    ),
    "terziario-confesercenti": (
        _Work("terziario-confesercenti", "V", _in_january(2)),
        ("235.19 159.45", "117.59 77.61", "39.20 25.87", "0 0", "0 0"),
    ),
    "terziario-confesercenti-apprentice": (
        _Work("terziario-confesercenti", "V", contract=Apprentice(6)),
        ("198.68 109.27", "99.34 59.60", "33.11 19.87", "0 0", "0 0"),
    ),
    "dmo-federdistribuzione": (
        _Work("dmo-federdistribuzione", "V", _in_january(2)),
        ("235.19 159.45", "117.59 77.61", "39.20 25.87", "0 0", "0 0"),
    ),
    "dmo-federdistribuzione-apprentice": (
        _Work("dmo-federdistribuzione", "V", contract=Apprentice(6)),
        ("198.68 109.27", "99.34 59.60", "33.11 19.87", "0 0", "0 0"),
    ),
    "metalmeccanico-federmeccanica": (
        _Work("metalmeccanico-federmeccanica", "C3", _in_january(3)),
        ("318.51 310.16", "159.26 105.11", "53.08 35.03", "0 0", "0 0"),
    ),
    "logistica-trasporto-confetra": (
        _Work("logistica-trasporto-confetra", "3", _in_january(3)),
        ("275.41 229.23", "165.24 123.93", "55.09 41.32", "0 0", "0 0"),
    ),
    "logistica-trasporto-confetra-viaggiante": (
        _Work(
            "logistica-trasporto-confetra-viaggiante",
            "H1",
            _in_january(3),
            full_time=39,
        ),
        ("266.58 221.85", "159.95 119.96", "53.31 39.98", "0 0", "0 0"),
    ),
    "autoscuole-unasca": (
        _Work(
            "autoscuole-unasca",
            "1",
            (_episode("p0", date(2025, 7, 1), date(2025, 12, 7)),),
        ),
        ("173.69 86.85", "104.21 52.11", "34.73 17.37", "0 0", "0 0"),
    ),
}


def _run(
    work: _Work,
    span: tuple[date, date],
    *,
    month: int = 6,
    opening: PeriodState | None = None,
) -> PeriodResult:
    day = Decimal(work.full_time) / 5
    if opening is None:
        zero = PeriodState.zero()
        opening = replace(
            zero, accrual=replace(zero.accrual, sickness_episodes=work.earlier)
        )
    paid_hours = ContributableHours((day * 13).quantize(Decimal(1)))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=work.ccnl,
                level_code=work.level,
                contract_type=work.contract,
                category=None if work.domestic else WorkerCategory.OPERAIO,
                roles=frozenset(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(day * 3),
                full_time_weekly_hours=WeeklyHours(Decimal(work.full_time)),
                full_time_week_days=None if work.domestic else 5,
                work_pattern=WorkPattern((day,) * 3 + (Decimal(0),) * 4),
            ),
            employer=EmployerProfile(headcount=Headcount(60), subsector=work.subsector),
            facts=PeriodFacts(
                events=(_episode("e", *span),),
                contributable_hours=paid_hours if work.domestic else None,
            ),
            opening_state=opening,
        )
    )


def _off_and_back(result: PeriodResult) -> tuple[Decimal, Decimal]:
    sick = [i for i in result.pay_items if "_evt0_" in i.item_id]
    off = sum((i.amount for i in sick if i.item_id.endswith("_abs")), Decimal(0))
    back = sum((i.amount for i in sick if not i.item_id.endswith("_abs")), Decimal(0))
    return off, back


@pytest.mark.parametrize(
    ("work", "span", "expected"),
    [
        pytest.param(
            work,
            span,
            amounts,
            id=f"{name}-{span}",
            marks=pytest.mark.census(work.ccnl),
        )
        for name, (work, expected) in _CASES.items()
        for span, amounts in zip(_SPANS, expected, strict=True)
    ],
)
def test_the_waiting_days_of_an_agreed_week(
    work: _Work, span: str, expected: str
) -> None:
    """Off for the agreed days alone, and back at the rate of the CCNL."""
    off, back = (Decimal(x) for x in expected.split())
    assert _off_and_back(_run(work, _SPANS[span])) == (off, back)


@pytest.mark.census(_FIPE)
def test_a_holiday_on_a_day_off_leaves_the_month_whole() -> None:
    """Ill from Thursday 24 to Sunday 27 December, Christmas and Boxing Day in it.

    Nothing of the three days of work is lost: 0 off, or as much back.
    """
    december = _run(
        _CASES[_FIPE][0], (date(2026, 12, 24), date(2026, 12, 27)), month=12
    )
    off, back = _off_and_back(december)
    assert off == back


@pytest.mark.parametrize(
    ("ccnl", "level", "full_time", "lost"),
    [
        ("lavoro-domestico-convivente-orario-ridotto", "BS", 30, "41.29"),
        ("lavoro-domestico-convivente", "DS", 54, "56.52"),
        ("lavoro-domestico-non-convivente", "DS", 40, "58.06"),
    ],
)
@pytest.mark.parametrize("span", ["monday-wednesday", "thursday-sunday"])
def test_domestic_work_counts_the_days_of_the_calendar(
    ccnl: str, level: str, full_time: int, lost: str, span: str
) -> None:
    """Thirtieths of the month: half of three days, worked or not."""
    work = _Work(ccnl, level, full_time=full_time, domestic=True)
    off, back = _off_and_back(_run(work, _SPANS[span]))
    assert off - back == Decimal(lost)


@pytest.mark.census(_FIPE)
@pytest.mark.parametrize(
    ("first", "may_pay", "given_back"),
    [
        pytest.param(27, "82.71 33.09", "42.36", id="from-wednesday"),
        pytest.param(28, "0 0", "0", id="from-thursday"),
    ],
)
def test_a_longer_certificate_gives_back_what_was_taken_off(
    first: int, may_pay: str, given_back: str
) -> None:
    """Ill to 31 May, five days or less; then to 10 June: the waiting days are paid.

    From Wednesday 27 May that day and Saturday, the fourth, are taken off,
    2 x 1,075.20 / 26 = 82.71, and INPS pays 80% of the second.  In June one day
    comes back, not three, at the pay of June: 1,101.36 / 26 = 42.36.  From
    Thursday nothing was taken off, the fourth day being a Sunday.
    """
    work, start = _CASES[_FIPE][0], date(2026, 5, first)
    may = _run(work, (start, date(2026, 5, 31)), month=5)
    assert _off_and_back(may) == tuple(Decimal(x) for x in may_pay.split())
    june = _run(work, (start, date(2026, 6, 10)), opening=may.closing_state)
    extension = [i.amount for i in june.pay_items if "_crnz_extension" in i.item_id]
    assert sum(extension, Decimal(0)) == Decimal(given_back)
