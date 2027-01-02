"""The notice bands of a CCNL: their checks and the band of a worker."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.rules import covers
from italian_payroll_engine.termination.notice.band.services import _band as _band_of
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.models import NoticeRules
from italian_payroll_engine.termination.notice.rules import notice_period
from italian_payroll_engine.termination.notice.services import NoticeTerms
from italian_payroll_engine.termination.notice.types import NoticeStart
from italian_payroll_engine.termination.notice.workdays.rules import period_of

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_WORK = load_ccnl("metalmeccanico-federmeccanica").work_rules
assert _WORK is not None
assert _WORK.notice is not None
RULES = _WORK.notice


def _band(up: int | None, months: int = 1, days: int = 0) -> NoticeBand:
    return NoticeBand(
        levels=("A",),
        causes=(_D,),
        up_to_months=up,
        months=months,
        days=days,
        indemnity_months=Decimal(1),
    )


@pytest.mark.parametrize(
    ("bands", "match"),
    [
        ((_band(60), _band(None), _band(120)), "grow in service"),
        ((_band(60), _band(60), _band(None)), "grow in service"),
        ((_band(60),), "grow in service"),
        ((_band(None), _band(None)), "grow in service"),
    ],
)
def test_the_bands_of_a_level_grow_to_an_open_end(
    bands: tuple[NoticeBand, ...], match: str
) -> None:
    """For each level and cause: ceilings once, growing, the last open."""
    with pytest.raises(ValidationError, match=match):
        NoticeRules(bands=bands, provenance=RULES.provenance)


@pytest.mark.parametrize("name", ["housed_bands", "apprentice_bands"])
def test_the_bands_kept_apart_grow_to_an_open_end_too(name: str) -> None:
    """A ceiling with nothing after it is refused, like among the bands."""
    data = {"bands": (_band(None),), "provenance": RULES.provenance}
    valid = NoticeRules.model_validate({**data, name: (_band(None),)})

    assert getattr(valid, name) == (_band(None),)
    with pytest.raises(ValidationError, match="must grow in service"):
        NoticeRules.model_validate({**data, name: (_band(60),)})


def test_the_seasonal_bands_grow_to_an_open_end_too() -> None:
    """Seasonal bands are checked as a ladder of their own."""
    valid = NoticeRules(
        bands=(_band(None),), seasonal_bands=(_band(None),), provenance=RULES.provenance
    )
    assert valid.seasonal_bands == (_band(None),)
    with pytest.raises(ValidationError, match="grow in service"):
        NoticeRules(
            bands=(_band(None),),
            seasonal_bands=(_band(60),),
            provenance=RULES.provenance,
        )


def test_a_band_has_a_length() -> None:
    """Zero months and zero days is no notice."""
    with pytest.raises(ValidationError, match="months, days or days per year"):
        _band(None, months=0)


def test_the_band_of_a_level_cause_and_service() -> None:
    """The ceiling is inclusive; another cause or level has none."""
    rules = NoticeRules(
        bands=(_band(60), _band(None, months=2)), provenance=RULES.provenance
    )

    assert rules.band("A", _D, 60) is rules.bands[0]
    assert rules.band("A", _D, 61) is rules.bands[1]
    assert rules.band("A", _R, 1) is None
    assert rules.band("B", _D, 1) is None


_I, _O = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO


def _of(category: WorkerCategory, up: int | None, days: int) -> NoticeBand:
    return NoticeBand(
        levels=("A",), causes=(_D,), up_to_months=up, days=days, categories=(category,)
    )


def test_the_band_of_a_category() -> None:
    """Each category its own ladder; an unknown category matches none of them."""
    bands = (_of(_I, 36, 30), _of(_I, None, 60), _of(_O, None, 12))
    rules = NoticeRules(bands=bands, provenance=RULES.provenance)

    assert rules.band("A", _D, 36, _I) is bands[0]
    assert rules.band("A", _D, 37, _I) is bands[1]
    assert rules.band("A", _D, 200, _O) is bands[2]
    assert rules.band("A", _D, 1) is None
    assert rules.band("A", _D, 1, WorkerCategory.QUADRO) is None


def test_a_band_without_categories_serves_every_category() -> None:
    """No categories named: the band of any category, known or not."""
    rules = NoticeRules(bands=(_band(None),), provenance=RULES.provenance)
    assert rules.band("A", _D, 1, _O) is rules.bands[0]
    assert rules.band("A", _D, 1) is rules.bands[0]


def test_each_category_grows_to_an_open_end() -> None:
    """A ladder per category: the operai without an open band fail."""
    with pytest.raises(ValidationError, match=r"\(operaio\)"):
        NoticeRules(
            bands=(_of(_I, None, 30), _of(_O, 48, 12)), provenance=RULES.provenance
        )


def test_a_band_may_start_on_its_own_day() -> None:
    """The band's start overrides the CCNL's; none keeps it."""
    own = NoticeBand(levels=("A",), causes=(_D,), days=12, starts=NoticeStart.DAY_AFTER)
    assert own.starts is NoticeStart.DAY_AFTER
    assert _band(None).starts is None


@pytest.mark.parametrize(
    ("received", "months", "days", "last"),
    [
        (date(2026, 2, 28), 1, 0, date(2026, 3, 28)),
        (date(2026, 1, 31), 1, 0, date(2026, 2, 28)),
        (date(2026, 3, 10), 1, 15, date(2026, 4, 25)),
        (date(2026, 12, 20), 0, 10, date(2026, 12, 30)),
        (date(2026, 11, 30), 2, 0, date(2027, 1, 30)),
    ],
)
def test_the_notice_runs_from_the_next_day(
    received: date, months: int, days: int, last: date
) -> None:
    """Art. 2963 c.c.: the corresponding day of the last month, then days."""
    band = _band(None, months, days)
    period = notice_period(band, received)

    assert period.first_day == date.fromordinal(received.toordinal() + 1)
    assert (period.last_day, period.band) == (last, band)


@pytest.mark.parametrize(
    ("received", "first", "last"),
    [
        (date(2026, 3, 10), date(2026, 3, 16), date(2026, 5, 14)),
        (date(2026, 3, 15), date(2026, 3, 16), date(2026, 5, 14)),
        (date(2026, 3, 16), date(2026, 4, 1), date(2026, 5, 30)),
        (date(2026, 12, 20), date(2027, 1, 1), date(2027, 3, 1)),
    ],
)
def test_a_notice_from_the_first_or_the_sixteenth(
    received: date, first: date, last: date
) -> None:
    """60 days from the first 1st or 16th after the act."""
    period = notice_period(
        _band(None, months=0, days=60), received, NoticeStart.FIRST_OR_SIXTEENTH
    )

    assert (period.first_day, period.last_day, period.days) == (first, last, 60)


@pytest.mark.parametrize(
    ("received", "first", "last"),
    [
        (date(2026, 3, 10), date(2026, 3, 15), date(2026, 4, 14)),
        (date(2026, 3, 14), date(2026, 3, 15), date(2026, 4, 14)),
        (date(2026, 3, 15), date(2026, 4, 1), date(2026, 4, 30)),
        (date(2026, 3, 16), date(2026, 4, 1), date(2026, 4, 30)),
        (date(2026, 2, 28), date(2026, 3, 1), date(2026, 3, 31)),
        (date(2026, 12, 31), date(2027, 1, 1), date(2027, 1, 31)),
    ],
)
def test_a_notice_from_the_first_or_the_fifteenth(
    received: date, first: date, last: date
) -> None:
    """One month from the first 1st or 15th after the act."""
    period = notice_period(
        _band(None, months=1, days=0), received, NoticeStart.FIRST_OR_FIFTEENTH
    )

    assert (period.first_day, period.last_day) == (first, last)


@pytest.mark.parametrize(
    ("months", "days", "last", "length"),
    [(2, 0, date(2026, 5, 9), 61), (0, 50, date(2026, 4, 28), 50)],
    ids=["two-months", "fifty-days"],
)
def test_a_notice_from_the_day_of_the_act(
    months: int, days: int, last: date, length: int
) -> None:
    """OOSS: the day the act is received is the first day of notice.

    2 months on 10 March run to 9 May (61 days); 50 days to 28 April.
    """
    period = notice_period(
        _band(None, months=months, days=days), date(2026, 3, 10), NoticeStart.SAME_DAY
    )

    assert (period.first_day, period.last_day) == (date(2026, 3, 10), last)
    assert period.days == length


def test_the_days_left_unworked() -> None:
    """Leaving before the notice ends leaves its last days; after, none."""
    period = notice_period(_band(None, 1), date(2026, 2, 28))

    assert period.days == 28
    assert period.unworked_days(date(2026, 3, 20)) == 8
    assert period.unworked_days(date(2026, 2, 28)) == 28
    assert period.unworked_days(date(2026, 3, 28)) == 0
    assert period.unworked_days(date(2026, 4, 2)) == 0


def test_a_level_the_ccnl_notice_omits_has_no_indemnity() -> None:
    """No band for the level: an incomplete rule issue, no amount."""
    terms = NoticeTerms(
        rules=NoticeRules(bands=(_band(None),), provenance=RULES.provenance),
        level="Z",
        seniority=SeniorityFact.since(date(2020, 1, 1), SenioritySource.PAYSLIP),
        ended_on=date(2026, 3, 31),
        ended_by=_D,
        just_cause=False,
        permanent=True,
        monthly=Decimal(2000),
        yearly_payments=Decimal(13),
        rule="ccnl/x:work_rules.notice",
        rule_version="1",
    )

    effect = _band_of(NoticeIndemnityEvent(date(2026, 3, 1)), terms)

    assert isinstance(effect, EventEffect)
    assert [(i.code, i.cause) for i in effect.issues] == [
        ("notice_band_missing", "rule")
    ]


@pytest.mark.parametrize(
    ("months", "part_month", "completed", "covered"),
    [
        (59, True, False, True),
        (60, False, False, True),
        (60, True, False, False),
        (61, False, False, False),
        (60, True, True, True),
        (61, False, True, False),
    ],
)
def test_a_ceiling_counts_the_service_to_the_day(
    months: int, part_month: bool, completed: bool, covered: bool
) -> None:
    """60 months and some days is beyond 60, unless the band counts completed months."""
    band = _band(60).model_copy(update={"completed_months": completed})
    assert covers(band, months, part_month=part_month) is covered


def test_an_open_band_covers_any_service() -> None:
    """No ceiling: any length of service."""
    assert covers(_band(None), 600, part_month=True)


@pytest.mark.parametrize(
    ("received", "part_month"),
    [(date(2026, 1, 20), False), (date(2026, 1, 21), True), (date(2026, 1, 19), True)],
)
def test_the_service_runs_past_its_months_off_the_anniversary(
    received: date, part_month: bool
) -> None:
    """A month of service completes on the day of the month of ``as_of``."""
    fact = SeniorityFact(
        months=0, as_of=date(2021, 1, 20), source=SenioritySource.EMPLOYER_RECORDS
    )
    assert fact.part_month_on(received) is part_month


def test_five_years_and_some_days_take_the_next_band() -> None:
    """Commercio level 1: 'oltre i cinque anni' the day after the anniversary."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.notice is not None
    within = work.notice.band("1", _D, 60, part_month=False)
    beyond = work.notice.band("1", _D, 60, part_month=True)
    assert within is not None
    assert beyond is not None
    assert (within.days, beyond.days) == (60, 90)


def test_a_bcc_ladder_counts_completed_years() -> None:
    """BCC art. 84: a part of a year adds nothing to the half month per year."""
    work = load_ccnl("bcc-credito-cooperativo").work_rules
    assert work is not None
    assert work.notice is not None
    bands = [
        b
        for b in work.notice.bands
        if b.up_to_months is not None and b.up_to_months % 12
    ]
    assert bands
    assert all(b.completed_months for b in bands)


def _role_band(up: int | None, days: int, roles: tuple[str, ...] = ()) -> NoticeBand:
    return NoticeBand(
        levels=("A",), causes=(_D,), up_to_months=up, days=days, roles=roles
    )


def test_a_role_takes_its_own_bands() -> None:
    """Alimentari art. 72: the intermedi apart from the impiegati of the level."""
    bands = (
        _role_band(36, 30),
        _role_band(None, 60),
        _role_band(48, 15, ("intermedio",)),
        _role_band(None, 45, ("intermedio",)),
    )
    rules = NoticeRules(bands=bands, provenance=RULES.provenance)

    assert rules.band("A", _D, 40) is bands[1]
    assert rules.band("A", _D, 40, roles=frozenset({"intermedio"})) is bands[2]
    assert rules.band("A", _D, 49, roles=frozenset({"intermedio", "x"})) is bands[3]
    assert rules.band("A", _D, 40, roles=frozenset({"x"})) is bands[1]


def test_a_role_without_bands_at_the_level_takes_the_common_ones() -> None:
    """The bands of a role at one level say nothing of another level."""
    apart = _role_band(None, 45, ("intermedio",)).model_copy(update={"levels": ("B",)})
    rules = NoticeRules(
        bands=(_role_band(None, 60), apart), provenance=RULES.provenance
    )
    role = frozenset({"intermedio"})

    assert rules.band("A", _D, 40, roles=role) is rules.bands[0]
    assert rules.band("B", _D, 40, roles=role) is apart
    assert rules.band("B", _D, 40) is None


def test_each_role_grows_to_an_open_end() -> None:
    """The bands of a role are a ladder of their own."""
    with pytest.raises(ValidationError, match="grow in service"):
        NoticeRules(
            bands=(_role_band(None, 60), _role_band(48, 15, ("intermedio",))),
            provenance=RULES.provenance,
        )


def _working(days: int) -> NoticeBand:
    return NoticeBand(levels=("A",), causes=(_D,), days=days, working_days=True)


def test_a_working_day_notice_counts_and_pays_working_days() -> None:
    """Ten working days of a five-day week from 11 March 2026: 11 to 24 March.

    Leaving on Friday 13 or Sunday 15 leaves seven; the calendar days of
    notice stay fourteen.
    """
    period = period_of(_working(10), date(2026, 3, 10), NoticeStart.DAY_AFTER, 5, None)

    assert (period.first_day, period.last_day, period.days) == (
        date(2026, 3, 11),
        date(2026, 3, 24),
        14,
    )
    assert period.counted == 10
    assert period.unworked_days(date(2026, 3, 13)) == 7
    assert period.unworked_days(date(2026, 3, 15)) == 7
    assert period.unworked_days(date(2026, 3, 24)) == 0
    assert not period.counts(date(2026, 3, 14))
    assert period.counts(date(2026, 3, 16))


def test_a_holiday_is_not_a_working_day_of_notice() -> None:
    """Six-day week from 21 April 2026: Liberation Day (Saturday 25) is skipped."""
    holidays = load_national_holidays()
    period = period_of(
        _working(6), date(2026, 4, 20), NoticeStart.DAY_AFTER, 6, holidays
    )

    assert period.last_day == date(2026, 4, 28)
    assert not period.counts(date(2026, 4, 25))
    assert period.counted == 6


def test_an_absence_moves_a_working_day_notice() -> None:
    """Sick 12-13 March: the ten working days end two working days later."""
    period = period_of(
        _working(10),
        date(2026, 3, 10),
        NoticeStart.DAY_AFTER,
        5,
        None,
        ((date(2026, 3, 12), date(2026, 3, 13)),),
    )

    assert period.last_day == date(2026, 3, 26)
    assert period.counted == 10
    assert not period.counts(date(2026, 3, 12))
    assert period.unworked_days(date(2026, 3, 13)) == 9


def test_a_calendar_notice_keeps_calendar_days() -> None:
    """Without a working week every day counts, as before."""
    period = notice_period(_band(None, 0, 10), date(2026, 3, 10))
    assert period.week_days is None
    assert (period.counted, period.unworked_days(date(2026, 3, 13))) == (10, 7)


@pytest.mark.parametrize(
    ("level", "category", "roles", "service", "term"),
    [
        ("4", WorkerCategory.OPERAIO, frozenset(), 30, (0, 28)),
        ("3", WorkerCategory.OPERAIO, frozenset(), 130, (0, 28)),
        ("6", WorkerCategory.IMPIEGATO, frozenset(), 70, (3, 0)),
        ("4", WorkerCategory.IMPIEGATO, frozenset(), 130, (2, 15)),
        ("4", WorkerCategory.IMPIEGATO, frozenset({"intermedio"}), 130, (2, 15)),
    ],
)
def test_the_pelletteria_notice(
    level: str,
    category: WorkerCategory,
    roles: frozenset[str],
    service: int,
    term: tuple[int, int],
) -> None:
    """Pelli e cuoio artt. 81, 89, 98: operai in weeks, the others in months."""
    work = load_ccnl("pelli-cuoio-industria-assopellettieri").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, _D, service, category, roles=roles)
    assert band is not None
    assert (band.months, band.days) == term
    resigned = work.notice.band("6", _R, 70, WorkerCategory.IMPIEGATO)
    assert resigned is not None
    assert (resigned.months, resigned.days) == (1, 15)


def test_the_start_applies_from_its_day() -> None:
    """RSA AIOP art. 66: the 1st or 16th only for an act from 11 December 2026."""
    work = load_ccnl("rsa-aiop").work_rules
    assert work is not None
    rules = work.notice
    assert rules is not None
    band = rules.band("D2", _D, 30)
    assert band is not None
    assert (band.months, band.days, band.working_days) == (0, 30, False)
    assert rules.start_of(band, date(2026, 12, 10)) is NoticeStart.DAY_AFTER
    assert rules.start_of(band, date(2026, 12, 11)) is NoticeStart.FIRST_OR_SIXTEENTH
    first = rules.band("A", _R, 300)
    assert first is not None
    assert (first.days, first.working_days) == (15, True)
    assert rules.tfr_base is True
    assert rules.band("D4", _D, 30) is None


@pytest.mark.parametrize(
    "prior_start", [NoticeStart.DAY_AFTER, NoticeStart.FIRST_OR_FIFTEENTH]
)
def test_a_band_start_prevails_from_the_day_only(prior_start: NoticeStart) -> None:
    """The dated band start replaces the configured prior start, or the default."""
    band = NoticeBand(levels=("1",), causes=(_D,), days=10, starts=NoticeStart.MONDAY)
    assert _WORK is not None
    assert _WORK.notice is not None
    rules = NoticeRules(
        bands=(band,),
        starts=NoticeStart.FIRST_OR_SIXTEENTH,
        starts_from=date(2026, 6, 1),
        provenance=_WORK.notice.provenance,
    )
    if prior_start is not NoticeStart.DAY_AFTER:
        rules = rules.model_copy(update={"starts_before": prior_start})
    plain = rules.model_copy(update={"starts_from": None})
    assert (
        rules.start_of(band, date(2026, 5, 31)),
        rules.start_of(band, date(2026, 6, 1)),
        plain.start_of(band, date(2020, 1, 1)),
    ) == (prior_start, NoticeStart.MONDAY, NoticeStart.MONDAY)


_QS = frozenset({"qualifica_speciale"})


@pytest.mark.parametrize(
    ("level", "cause", "category", "roles", "service", "term"),
    [
        ("E2", _R, WorkerCategory.OPERAIO, frozenset(), 200, (0, 15)),
        ("D2", _D, None, _QS, 70, (1, 15)),
        ("D2", _R, None, _QS, 70, (0, 22)),
        ("E1", _D, None, _QS, 130, (1, 15)),
        ("A1", _D, WorkerCategory.QUADRO, frozenset(), 130, (4, 0)),
        ("C1", _R, WorkerCategory.IMPIEGATO, frozenset(), 30, (0, 22)),
        ("F", _R, WorkerCategory.IMPIEGATO, frozenset(), 130, (1, 0)),
    ],
)
def test_the_chimica_notice(
    level: str,
    cause: TerminationCause,
    category: WorkerCategory | None,
    roles: frozenset[str],
    service: int,
    term: tuple[int, int],
) -> None:
    """Chimica art. 41: operai, qualifiche speciali, quadri and impiegati."""
    work = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, service, category, roles=roles)
    assert band is not None
    assert (band.months, band.days) == term
    assert work.notice.starts is NoticeStart.FIRST_OR_SIXTEENTH
    assert work.notice.band("F", _D, 10, roles=_QS) is None


def test_the_lubrificanti_notice() -> None:
    """Chimica chapter XVII: Lubrificanti e GPL, four service bands."""
    work = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert work is not None
    rules = work.subsector_rules["lubrificanti"].notice
    assert rules is not None
    top = rules.band("Q1", _D, 200, WorkerCategory.QUADRO)
    assert top is not None
    assert top.months == 8
    half = rules.band("C", _R, 30, WorkerCategory.IMPIEGATO)
    assert half is not None
    assert (half.months, half.days) == (1, 15)
    worker = rules.band("I", _D, 300, WorkerCategory.OPERAIO)
    assert worker is not None
    assert worker.months == 2


@pytest.mark.parametrize(
    ("ccnl", "level", "category", "service", "term", "working"),
    [
        (
            "logistica-trasporto-confetra",
            "1",
            WorkerCategory.IMPIEGATO,
            30,
            (1, 7),
            False,
        ),
        (
            "logistica-trasporto-confetra",
            "2",
            WorkerCategory.IMPIEGATO,
            70,
            (1, 0),
            False,
        ),
        (
            "logistica-trasporto-confetra",
            "6",
            WorkerCategory.OPERAIO,
            300,
            (0, 6),
            True,
        ),
        (
            "logistica-trasporto-confetra-viaggiante",
            "A3",
            WorkerCategory.OPERAIO,
            30,
            (0, 20),
            False,
        ),
        (
            "logistica-trasporto-confetra-viaggiante",
            "E2",
            WorkerCategory.OPERAIO,
            30,
            (0, 15),
            False,
        ),
        (
            "logistica-trasporto-confetra-viaggiante",
            "L119",
            WorkerCategory.OPERAIO,
            30,
            (0, 6),
            True,
        ),
    ],
)
def test_the_logistica_resignation(
    ccnl: str,
    level: str,
    category: WorkerCategory,
    service: int,
    term: tuple[int, int],
    working: bool,
) -> None:
    """Logistica art. 36: impiegati resign at half, operai as they are dismissed."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    rules = work.notice
    assert rules is not None
    band = rules.band(level, _R, service, category)
    assert band is not None
    assert (band.months, band.days, band.working_days) == (*term, working)
    assert rules.tfr_base is True
    if category is WorkerCategory.OPERAIO:
        assert rules.start_of(band, date(2026, 3, 3)) is NoticeStart.DAY_AFTER


@pytest.mark.parametrize(
    ("level", "cause", "category", "roles", "service", "term"),
    [
        ("7", _R, WorkerCategory.OPERAIO, frozenset(), 300, (0, 6)),
        ("6", _R, None, frozenset({"intermedio"}), 30, (0, 7)),
        ("4", _D, None, frozenset({"intermedio"}), 130, (2, 0)),
        ("1S", _R, WorkerCategory.QUADRO, frozenset(), 70, (1, 15)),
        ("3", _R, WorkerCategory.IMPIEGATO, frozenset(), 30, (0, 22)),
        ("8", _D, WorkerCategory.IMPIEGATO, frozenset(), 130, (2, 0)),
    ],
)
def test_the_minerarie_notice(
    level: str,
    cause: TerminationCause,
    category: WorkerCategory | None,
    roles: frozenset[str],
    service: int,
    term: tuple[int, int],
) -> None:
    """Attività minerarie: operai, intermedi, quadri and impiegati."""
    work = load_ccnl("attivita-minerarie-assorisorse").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, service, category, roles=roles)
    assert band is not None
    assert (band.months, band.days) == term


@pytest.mark.parametrize(
    ("level", "cause", "category", "roles", "service", "term"),
    [
        ("F", _R, WorkerCategory.OPERAIO, frozenset(), 300, (0, 15)),
        ("D1", _R, None, frozenset({"qualifica_speciale"}), 70, (0, 22)),
        ("E2", _D, None, frozenset({"qualifica_speciale"}), 130, (1, 15)),
        ("A", _D, WorkerCategory.QUADRO, frozenset(), 130, (4, 0)),
        ("C2", _R, WorkerCategory.IMPIEGATO, frozenset(), 30, (0, 22)),
    ],
)
def test_the_ceramica_sanitaria_notice(
    level: str,
    cause: TerminationCause,
    category: WorkerCategory | None,
    roles: frozenset[str],
    service: int,
    term: tuple[int, int],
) -> None:
    """Ceramica art. 49: operai, qualifiche speciali, impiegati and quadri."""
    work = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, service, category, roles=roles)
    assert band is not None
    assert (band.months, band.days) == term
    assert work.notice.band("E1", _D, 10, WorkerCategory.IMPIEGATO) is None


@pytest.mark.parametrize(
    ("level", "cause", "category", "roles", "service", "term"),
    [
        ("F", _R, WorkerCategory.OPERAIO, frozenset(), 60, (0, 6)),
        ("C1", _D, WorkerCategory.OPERAIO, frozenset(), 61, (0, 8)),
        ("B1", _D, WorkerCategory.OPERAIO, frozenset(), 121, (0, 12)),
        ("D2", _R, WorkerCategory.IMPIEGATO, frozenset(), 59, (1, 0)),
        ("C3", _D, WorkerCategory.IMPIEGATO, frozenset(), 60, (2, 15)),
        ("A", _D, WorkerCategory.QUADRO, frozenset(), 120, (5, 0)),
        (
            "C2",
            _D,
            WorkerCategory.OPERAIO,
            frozenset({"qualifica_speciale"}),
            10,
            (1, 15),
        ),
    ],
)
def test_the_ceramica_industria_notice(
    level: str,
    cause: TerminationCause,
    category: WorkerCategory | None,
    roles: frozenset[str],
    service: int,
    term: tuple[int, int],
) -> None:
    """Ceramica art. 49: operai in days, the others by category."""
    work = load_ccnl("ceramica-industria-confindustria").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, service, category, roles=roles)
    assert band is not None
    assert (band.months, band.days) == term
    assert work.notice.band("E1", _D, 10, WorkerCategory.IMPIEGATO) is None


@pytest.mark.parametrize(
    ("ccnl", "level", "cause", "category", "roles", "service", "term"),
    [
        ("federcasa", "Bs", _R, None, frozenset(), 10, (1, 15)),
        ("noleggio-autobus-conducente-anav", "C4", _R, None, frozenset(), 10, (0, 7)),
        (
            "occhiali-occhialeria-industria",
            "4S",
            _R,
            None,
            frozenset({"intermedio"}),
            60,
            (0, 7),
        ),
        (
            "occhiali-occhialeria-industria",
            "4",
            _D,
            WorkerCategory.OPERAIO,
            frozenset(),
            200,
            (0, 18),
        ),
        ("occhiali-occhialeria-industria", "Q", _R, None, frozenset(), 61, (3, 0)),
        ("universita-tecnologi-aran", "TECNOLOGO", _R, None, frozenset(), 61, (1, 15)),
        ("turismo-confesercenti", "6S", _R, None, frozenset(), 61, (0, 20)),
    ],
)
def test_the_resignation_and_role_bands_of_five_ccnls(
    ccnl: str,
    level: str,
    cause: TerminationCause,
    category: WorkerCategory | None,
    roles: frozenset[str],
    service: int,
    term: tuple[int, int],
) -> None:
    """Halved resignations, rounded down; intermedi by role; operai in days."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, service, category, roles=roles)
    assert band is not None
    assert (band.months, band.days) == term


@pytest.mark.parametrize(
    ("level", "cause", "service", "days"),
    [
        ("Q", _D, 60, 60),
        ("1", _R, 61, 90),
        ("3S", _D, 121, 60),
        ("4S", _R, 100, 30),
        ("5", _D, 10, 20),
        ("6", _R, 200, 20),
        ("6", _D, 30, 15),
    ],
)
def test_the_distribuzione_cooperativa_notice(
    level: str, cause: TerminationCause, service: int, days: int
) -> None:
    """ANCC art. 200: calendar days by level group, the same for resignation."""
    work = load_ccnl("distribuzione-cooperativa-ancc").work_rules
    assert work is not None
    assert work.notice is not None
    assert work.notice.tfr_base is False
    band = work.notice.band(level, cause, service)
    assert band is not None
    assert (band.months, band.days) == (0, days)
