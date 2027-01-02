"""Cumulated CCNL sick pay: treatment chain, three-year comporto, short absences.

Rules of CCNL Federmeccanica, Sez. Quarta Titolo VI Art. 2 (FIOM-CGIL text
of 5 February 2021, pp. 196-199): up to 3 years of seniority, the first 122
days of the treatment chain in full and the later ones at 80%, comporto of
183 days "riferiti alle assenze complessivamente verificatesi nei tre anni
precedenti"; the treatment "ricomincia ex novo" for sickness "intervenuto
dopo un periodo di 61 giorni di calendario dalla ripresa del servizio"; the
first three days of the fourth short absence (at most 5 days) of a calendar
year at 66%, of the fifth and later at 50%.  Every count is read off the
calendar by hand.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.sickness.cumulation.dependants.models import (
    DependantsRate,
)
from italian_payroll_engine.sickness.cumulation.rules import (
    CcnlDay,
    CumulativeTreatment,
    ShortAbsence,
    SicknessWorker,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.condition.models import (
    ShortAbsenceReduction,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.window.rules import window_start

_ONE = Decimal(1)
_REDUCED = Decimal("0.80")
_CUMULATION = SicknessCumulation(
    window_years=3,
    reset_after_days=61,
    reduced_integration_rate=_REDUCED,
    bands=(
        SicknessSeniorityBand(
            seniority_months_from=0, full_pay_days=122, comporto_days=183
        ),
        SicknessSeniorityBand(
            seniority_months_from=36, full_pay_days=153, comporto_days=274
        ),
    ),
    short_absences=ShortAbsenceReduction(
        max_days=5,
        from_event=4,
        first_days=3,
        rates=(Decimal("0.66"), Decimal("0.50")),
    ),
)
_RULES = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    cumulation=_CUMULATION,
)


def _episode(
    episode_id: str, first: date, last: date, exempt: bool | None = None
) -> SicknessEpisode:
    return SicknessEpisode(episode_id, first, last, short_absence_exempt=exempt)


def _treatment(
    episode: SicknessEpisode,
    *earlier: SicknessEpisode,
    worker: SicknessWorker | None = None,
) -> CumulativeTreatment:
    return CumulativeTreatment(
        _RULES, _CUMULATION, episode, earlier, worker or SicknessWorker()
    )


def _seniority(months: int) -> SicknessWorker:
    fact = SeniorityFact(months, date(2026, 1, 1), SenioritySource.PAYSLIP)
    return SicknessWorker(seniority=fact)


_SPRING = _episode("spring", date(2026, 1, 1), date(2026, 5, 31))


@pytest.mark.parametrize(
    ("start", "chain"),
    [(date(2026, 7, 31), 151), (date(2026, 8, 1), 0)],
    ids=["60_days_of_work", "61_days_of_work"],
)
def test_the_chain_restarts_after_61_days_of_work(start: date, chain: int) -> None:
    """Back at work on 1 June: 1 June to 30 July are 60 days, to 31 July 61.

    January to May are 31 + 28 + 31 + 30 + 31 = 151 days.
    """
    treatment = _treatment(_episode("next", start, start), _SPRING)
    assert treatment.chain[0] == chain


def test_short_school_protection_and_pay_restart_on_september_first() -> None:
    """Art. 35 c. 6: August 31 is day 31, September 1 starts a fresh bank."""
    work = load_ccnl("istruzione-ricerca-aran").work_rules
    assert work is not None
    rules = work.sickness_rules_by_role["school_short_appointment"]
    cumulation = rules.cumulation
    assert cumulation is not None
    past = _episode("past", date(2026, 8, 1), date(2026, 8, 30))
    august, september = date(2026, 8, 31), date(2026, 9, 1)
    current = _episode("current", august, september)
    treatment = CumulativeTreatment(
        rules, cumulation, current, (past,), SicknessWorker()
    )
    assert treatment.comporto_count(august) == 31
    assert treatment.day(1, august).beyond_comporto
    assert treatment.paid_rate(august) == Decimal(0)
    assert treatment.comporto_count(september) == 1
    assert not treatment.day(2, september).beyond_comporto
    assert treatment.paid_rate(september) == Decimal("0.5")


def test_certified_therapy_keeps_full_pay_and_uses_no_short_sickness_day() -> None:
    """The 30th ordinary day followed by one therapy day still counts as 30."""
    work = load_ccnl("istruzione-ricerca-aran").work_rules
    assert work is not None
    rules = work.sickness_rules_by_role["school_short_appointment"]
    cumulation = rules.cumulation
    assert cumulation is not None
    march, april = date(2026, 3, 31), date(2026, 4, 1)
    ordinary = _episode("ordinary", date(2026, 3, 1), date(2026, 3, 30))
    therapy = replace(
        _episode("therapy", march, march), excluded_comporto_days=(march,)
    )
    treatment = CumulativeTreatment(
        rules, cumulation, therapy, (ordinary,), SicknessWorker()
    )
    assert treatment.comporto_count(march) == 30
    assert treatment.day(1, march).rate == Decimal(1)
    following = CumulativeTreatment(
        rules,
        cumulation,
        _episode("following", april, april),
        (ordinary, therapy),
        SicknessWorker(),
    )
    assert following.comporto_count(april) == 31
    assert following.day(1, april).beyond_comporto


def test_the_window_is_the_three_years_ending_on_the_day() -> None:
    """FIOM-CGIL: sickness on 10 March 2022 counts from 11 March 2019."""
    assert window_start(date(2022, 3, 10), 3) == date(2019, 3, 11)


def test_the_window_of_29_february_starts_on_1_march() -> None:
    """2025 has no 29 February: 28 February 2025 is the day before."""
    assert window_start(date(2028, 2, 29), 3) == date(2025, 3, 1)


def test_the_window_keeps_the_days_within_three_years() -> None:
    """On 5 March 2026 the window starts on 6 March 2023: 6-10 March count."""
    old = _episode("old", date(2023, 3, 1), date(2023, 3, 10))
    treatment = _treatment(_episode("new", date(2026, 3, 4), date(2026, 3, 9)), old)
    assert treatment.window_days(date(2026, 3, 5)) == 5 + 2


def test_day_122_is_paid_in_full_and_day_123_at_80() -> None:
    """From 1 January, day 122 is 2 May and day 123 is 3 May."""
    treatment = _treatment(_SPRING)
    assert treatment.day(1, date(2026, 5, 2)).rate == _ONE
    assert treatment.day(1, date(2026, 5, 3)) == CcnlDay(False, _REDUCED, _REDUCED)
    assert treatment.first_reduced() == date(2026, 5, 3)


def test_reduced_days_go_by_the_dependants_of_the_worker() -> None:
    """3 May is the first reduced day: 90% with two dependants, not with one."""
    rule = _CUMULATION.model_copy(
        update={"dependants_rate": DependantsRate(more_than=1, rate=Decimal("0.9"))}
    )
    rates = [
        CumulativeTreatment(_RULES, rule, replace(_SPRING, dependants=n), ())
        .day(1, date(2026, 5, 3))
        .rate
        for n in (1, 2)
    ]
    assert rates == [_REDUCED, Decimal("0.9")]


def test_day_184_is_past_the_comporto() -> None:
    """From 1 January, day 183 is 2 July and day 184 is 3 July."""
    long = _episode("long", date(2026, 1, 1), date(2026, 7, 31))
    treatment = _treatment(long)
    assert not treatment.day(1, date(2026, 7, 2)).beyond_comporto
    assert treatment.day(1, date(2026, 7, 3)).beyond_comporto


@pytest.mark.parametrize(
    ("months", "full_pay_days"), [(35, 122), (36, 153)], ids=["35", "36"]
)
def test_the_band_is_the_one_of_the_first_day(months: int, full_pay_days: int) -> None:
    """Months of seniority on 1 January 2026, the first day of the episode."""
    treatment = _treatment(_SPRING, worker=_seniority(months))
    assert treatment.band.full_pay_days == full_pay_days


def _shorts(*exempt: bool | None) -> tuple[SicknessEpisode, ...]:
    """Return two-day absences from the Mondays of February 2026.

    Returns:
        One episode per exemption, from 2, 9, 16 and 23 February.
    """
    return tuple(
        _episode(f"s{k}", date(2026, 2, 2 + 7 * k), date(2026, 2, 3 + 7 * k), flag)
        for k, flag in enumerate(exempt)
    )


_MARCH = date(2026, 3, 2), date(2026, 3, 3)


@pytest.mark.parametrize(
    ("earlier", "own", "expected"),
    [
        ((False, False, False), False, ShortAbsence(Decimal("0.66"))),
        ((False, False, False, False), False, ShortAbsence(Decimal("0.50"))),
        ((False, False, False), True, ShortAbsence()),
        ((False, False, False), None, ShortAbsence(unknown=True)),
        ((False, False, None), False, ShortAbsence(_ONE, unknown=True)),
        ((False, False, True), False, ShortAbsence()),
        ((False, False), None, ShortAbsence()),
    ],
    ids=[
        "fourth",
        "fifth",
        "own_exempt",
        "own_unknown",
        "earlier_unknown",
        "earlier_exempt_not_counted",
        "third",
    ],
)
def test_rank_of_a_short_absence(
    earlier: tuple[bool | None, ...], own: bool | None, expected: ShortAbsence
) -> None:
    """The absences of February rank the one of 2-3 March."""
    episode = _episode("m", *_MARCH, own)
    assert _treatment(episode, *_shorts(*earlier)).short == expected


def test_a_long_absence_is_not_short() -> None:
    """Six days are more than the five of a short absence."""
    episode = _episode("m", date(2026, 3, 2), date(2026, 3, 7), False)
    assert _treatment(episode, *_shorts(False, False, False)).short == ShortAbsence()


def test_short_absences_of_another_year_do_not_count() -> None:
    """Three absences of December 2025 leave March 2026 the first."""
    december = tuple(
        _episode(f"d{k}", date(2025, 12, 1 + 7 * k), date(2025, 12, 2 + 7 * k), False)
        for k in range(3)
    )
    episode = _episode("m", *_MARCH, False)
    assert _treatment(episode, *december).short == ShortAbsence()


def test_the_first_three_days_of_a_fourth_short_absence_are_reduced() -> None:
    """Days 1-3 at 66%, waiting days included; day 4 in full."""
    episode = _episode("m", date(2026, 3, 2), date(2026, 3, 5), False)
    treatment = _treatment(episode, *_shorts(False, False, False))
    third = treatment.day(3, date(2026, 3, 4))
    assert third == CcnlDay(False, Decimal("0.66"), Decimal("0.66"))
    assert treatment.day(4, date(2026, 3, 5)).rate == _ONE


@pytest.mark.parametrize(
    ("index", "beyond"),
    [(183, False), (184, True)],
    ids=["last-day-of-the-illness", "first-day-past-it"],
)
def test_one_illness_may_end_before_the_window(index: int, beyond: bool) -> None:
    """Orafi art. 35: 183 days of one illness within the 274 of the window.

    The episode from 1 January 2026 has 183 days on 2 July: the window holds
    them (183 of 274), the illness is past its own comporto from day 184.
    """
    band = _CUMULATION.bands[0].model_copy(
        update={"comporto_days": 274, "single_comporto_days": 183}
    )
    cumulation = _CUMULATION.model_copy(update={"bands": (band,)})
    rules = _RULES.model_copy(update={"cumulation": cumulation})
    episode = _episode("long", date(2026, 1, 1), date(2026, 8, 31))
    treatment = CumulativeTreatment(rules, cumulation, episode, (), SicknessWorker())
    day = date(2026, 1, 1) + timedelta(days=index - 1)

    assert treatment.day(index, day).beyond_comporto is beyond


@pytest.mark.parametrize(
    ("fixed_term", "beyond_on_121"),
    [(True, True), (False, False)],
    ids=["fixed-term", "permanent"],
)
def test_a_fixed_term_worker_may_have_a_shorter_comporto(
    fixed_term: bool, beyond_on_121: bool
) -> None:
    """Alimentari art. 47: 4 months (120 days) for a fixed-term contract.

    The episode from 1 January 2026 has its 120th day on 30 April, the
    121st on 1 May; the band's comporto (183) would keep it.
    """
    cumulation = _CUMULATION.model_copy(update={"fixed_term_comporto_days": 120})
    rules = _RULES.model_copy(update={"cumulation": cumulation})
    episode = _episode("long", date(2026, 1, 1), date(2026, 6, 30))
    treatment = CumulativeTreatment(
        rules, cumulation, episode, (), SicknessWorker(fixed_term=fixed_term)
    )

    assert not treatment.day(120, date(2026, 4, 30)).beyond_comporto
    assert treatment.day(121, date(2026, 5, 1)).beyond_comporto is beyond_on_121


def test_the_annual_full_pay_days_count_the_days_of_the_sickness() -> None:
    """Ten days by 10 January; a day before the sickness has none."""
    bands = tuple(
        band.model_copy(update={"annual_full_pay_days": 100})
        for band in _CUMULATION.bands
    )
    cumulation = _CUMULATION.model_copy(update={"bands": bands})
    rules = _RULES.model_copy(update={"cumulation": cumulation})
    treatment = CumulativeTreatment(rules, cumulation, _SPRING, (), SicknessWorker())

    assert treatment.chain_days(date(2026, 1, 10)) == 10
    assert treatment.chain_days(date(2025, 12, 31)) == 0
