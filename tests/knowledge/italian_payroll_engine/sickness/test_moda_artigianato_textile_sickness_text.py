"""Area Tessile/Moda artigianato, arts. 109 and 118: sickness by sector and category.

Signed text of 16 July 2024 (PDF a42631366ff4, pp. 127 and 132):

- operai of Pulitintolavanderia: 80% to the 8th day, 100% of the net pay from the
  9th, from the first when the illness lasts over 21 days;
- operai of Occhialeria: 80% to the 20th day, 100% of the net pay from the 21st,
  from the first when the illness lasts over 28 days;
- impiegati of Tessile, Abbigliamento, Calzaturiero and Pulitintolavanderia: the
  whole pay "per i primi tre mesi" and half "per i successivi 3 mesi", 4 and 6
  over ten years of service;
- impiegati of Occhialeria: "dal 1° al 180° giorno il 100% della retribuzione".

A day is a 26th, Monday to Saturday.  INPS pays an operaio 50% from the 4th day
and an impiegato of the artisan firms nothing.  Against a net target the INPS part
is grossed up by 1 / 0.9056 (9.19% INPS and 0.25% FSBA for 20 employees).  The
whole pay of the days of a band is rounded to the cent first and its parts are taken
from it.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "tessile-moda-artigianato-confartigianato"
_KEYS = ("carenza_pay", "inps_indemnity", "employer_integration")
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_QUADRO = WorkerCategory.QUADRO
_TEXTILE = (
    None,
    "tessile_abbigliamento",
    "calzaturiero",
    "lavorazioni_a_mano",
    "pulitintolavanderie",
)
pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _sick(
    subsector: str | None,
    category: WorkerCategory,
    first: date,
    last: date,
    *,
    month: int | None = None,
    level: str = "4",
    hired: date = date(2025, 1, 1),
) -> tuple[str, ...]:
    """Pay one month of an illness, the last one by default.

    Returns:
        The waiting days, the INPS part and the top-up.
    """
    result = run(
        "regular",
        month or last.month,
        ccnl=_AGREEMENT,
        hired=hired,
        events=(SicknessEpisode("s", first, last),),
        employment={"level_code": level, "category": category},
        employer={"subsector": subsector},
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    return tuple(str(decision.inputs[key]) for key in _KEYS)


def test_eyewear_operai_have_80_per_cent_to_the_twentieth_day() -> None:
    """2-20 March, 19 days, level 3: 1,572.09 / 26 = 60.4650 a day.

    Waiting days 3 x 60.4650 x 80% = 145.12; fourteen days at 80%, 677.21, less
    the INPS half, 423.26, leave 253.95.
    """
    paid = _sick(
        "occhialeria", _OPERAIO, date(2026, 3, 2), date(2026, 3, 20), level="3"
    )
    assert paid == ("145.12", "423.26", "253.95")


def test_eyewear_operai_have_the_first_days_whole_over_28_days() -> None:
    """2-29 March is 28 days, 80%; the 30th brings 3 x 60.4650 = 181.40."""
    first = date(2026, 3, 2)
    waiting = [
        _sick("occhialeria", _OPERAIO, first, date(2026, 3, day), level="3")[0]
        for day in (29, 30)
    ]
    assert waiting == ["145.12", "181.40"]


def test_laundry_operai_have_80_per_cent_to_the_eighth_day() -> None:
    """2-9 March is 8 days, level 3: 1,550.83 / 26 = 59.6473 a day.

    Waiting days 3 x 59.6469 x 80% = 143.15; the four days to the eighth at 80%,
    190.87, less the INPS half of 238.59, 119.30, leave 71.57.  The ninth day is whole
    and net: INPS 29.83 and 59.65 - 29.82 / 0.9056 = 26.71 more.
    """
    first = date(2026, 3, 2)
    eight, nine = (
        _sick("pulitintolavanderie", _OPERAIO, first, date(2026, 3, day), level="3")
        for day in (9, 10)
    )
    assert eight == ("143.15", "119.30", "71.57")
    assert nine == ("143.15", "149.13", "98.28")


@pytest.mark.parametrize("subsector", _TEXTILE)
def test_textile_clerks_have_the_first_days_whole(subsector: str | None) -> None:
    """2-6 March, five days, no INPS: three and two days of the whole pay.

    Level 4: 1,617.92 x 5 / 26 = 311.14, of which 186.68 for the first three.
    """
    monthly = {
        "calzaturiero": ("187.61", "125.07"),
        "lavorazioni_a_mano": ("185.65", "123.77"),
        "pulitintolavanderie": ("186.66", "124.43"),
    }
    waiting, rest = monthly.get(subsector or "", ("186.68", "124.46"))
    paid = _sick(subsector, _IMPIEGATO, date(2026, 3, 2), date(2026, 3, 6))
    assert paid == (waiting, "0.00", rest)


@pytest.mark.parametrize("category", [_IMPIEGATO, _QUADRO])
def test_textile_clerks_have_half_pay_after_three_months(
    category: WorkerCategory,
) -> None:
    """From 2 January the whole pay ends on 1 April and the half on 1 July.

    Level 4, 1,617.92: March whole; April one day, 62.23, and half of the other
    1,555.69, 777.85; May half, 808.96; July one day at half, 31.12.
    """
    level = "4" if category is _IMPIEGATO else "6S"
    first, last = date(2026, 1, 2), date(2026, 7, 31)
    paid = [
        _sick(None, category, first, last, month=month, level=level)[2]
        for month in (3, 4, 5, 7)
    ]
    expected = {
        _IMPIEGATO: ["1617.92", "840.08", "808.96", "31.12"],
        # 2,060.57 a month, 79.25 a day.
        _QUADRO: ["2060.57", "1069.91", "1030.29", "39.63"],
    }
    assert paid == expected[category]


@pytest.mark.parametrize(
    ("hired", "april", "june"),
    [
        (date(2016, 1, 1), "1655.12", "827.56"),
        (date(2016, 2, 1), "859.39", "827.56"),
    ],
    ids=["ten-years-on-the-first-day", "a-month-less"],
)
def test_ten_years_of_service_bring_the_longer_scale(
    hired: date, april: str, june: str
) -> None:
    """Level 4 with four steps, 1,617.92 + 37.20 = 1,655.12.

    Ten years completed on 2 January 2026: whole to 1 May, so April is whole.  A
    month less: 1 April whole, 63.66, and half of the rest, 795.73.
    """
    first, last = date(2026, 1, 2), date(2026, 6, 30)
    paid = [
        _sick(None, _IMPIEGATO, first, last, month=month, hired=hired)[2]
        for month in (4, 6)
    ]
    assert paid == [april, june]


def test_eyewear_clerks_have_the_whole_pay_for_180_days() -> None:
    """Level 4 of the occhialeria, 1,673.65 / 26 = 64.3712 a day.

    2-6 March: 321.86, of which 193.11 for the first three days.  From 5 January
    the 180th day is 3 July: May whole, July three days, 193.11.
    """
    short = _sick("occhialeria", _IMPIEGATO, date(2026, 3, 2), date(2026, 3, 6))
    assert short == ("193.11", "0.00", "128.75")
    first, last = date(2026, 1, 5), date(2026, 7, 31)
    paid = [
        _sick("occhialeria", _IMPIEGATO, first, last, month=month)[2]
        for month in (5, 7)
    ]
    assert paid == ["1673.65", "193.11"]


@pytest.mark.parametrize("subsector", ["chimica", "vetro"])
def test_the_textile_scale_does_not_reach_the_chemical_clerks(subsector: str) -> None:
    """Art. 98 p. 117, every worker: no waiting day up to 6 days, then whole.

    Level 3, 1,649.46 / 26 = 63.4408: 2-6 March two days, 126.88.  From 2 January
    May is whole, where art. 118 would halve it.
    """
    short = _sick(subsector, _IMPIEGATO, date(2026, 3, 2), date(2026, 3, 6), level="3")
    assert short == ("0.00", "0.00", "126.88")
    may = _sick(
        subsector, _IMPIEGATO, date(2026, 1, 2), date(2026, 6, 30), month=5, level="3"
    )
    assert may[2] == "1649.46"


def test_clerks_keep_the_job_over_21_months() -> None:
    """Art. 97 p. 116: 12 months in 21, 90 days more with a certified disability."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    for category in (_IMPIEGATO, _QUADRO):
        cumulation = work.sickness_rules_by_category[category].cumulation
        assert cumulation is not None
        assert {b.window_months for b in cumulation.bands} == {21}
        assert {b.comporto_months for b in cumulation.bands} == {12}
        assert cumulation.disabled_comporto_increase is not None
        eyewear = work.subsector_rules["occhialeria"].sickness_rules_by_category
        (window,) = eyewear[category].comporto_windows
        assert (window.comporto_days, window.window_months) == (365, 21)
        assert eyewear[category].disabled_comporto_days == 455
        assert eyewear[category].max_duration_days == 365
