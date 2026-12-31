"""The notice tables of further CCNLs, read off the clause of each.

- FIAIP, Impianti sportivi and Ortofrutticoli: calendar days by level group
  and service (up to five years, up to ten, over ten), alike for either
  cause, from the 1st or the 16th.
- Farmacie private and Radiotelevisive: calendar days by level alone.
- Dirigenza sanitaria (both areas): 8 months up to two years, 15 more days
  for each later year up to 4 more months; 3 months on a resignation.
- ANAS, Poste italiane and Università: 2, 3 or 4 months on a dismissal by
  service (up to five years, up to ten, over ten).
- Consorzi agrari: 2 months up to five years, then 3, from the 1st or the
  16th.
- Formazione professionale: 3 months on a dismissal; on a resignation 2
  months up to level IV, 3 above.
- Scuole private laiche: 1 month up to ten years and 2 over for levels I
  and II, 3 months for III to VII, 4 for VIII.
- Cemento: by area and service (up to five years, up to ten, over ten).
- Ferroviario Agens: 4 months for Quadri and A, 3 for B and C, 2 for D to F.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_QUADRO = WorkerCategory.QUADRO


def _notice(ccnl_id: str) -> NoticeRules:
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.notice is not None
    return work.notice


@pytest.mark.parametrize(
    ("ccnl_id", "level", "service", "days"),
    [
        ("agenti-immobiliari-fiaip", "Q", 60, 60),
        ("agenti-immobiliari-fiaip", "I", 61, 90),
        ("agenti-immobiliari-fiaip", "III", 121, 60),
        ("agenti-immobiliari-fiaip", "IV", 120, 30),
        ("agenti-immobiliari-fiaip", "VI", 121, 20),
        ("impianti-sportivi-sport", "I", 121, 120),
        ("impianti-sportivi-sport", "II", 1, 30),
        ("impianti-sportivi-sport", "V", 121, 45),
        ("impianti-sportivi-sport", "VI", 60, 15),
        ("ortofrutticoli-agrumari", "Q", 120, 90),
        ("ortofrutticoli-agrumari", "3", 61, 45),
        ("ortofrutticoli-agrumari", "4", 60, 20),
        ("ortofrutticoli-agrumari", "6S", 121, 20),
        ("ortofrutticoli-agrumari", "7", 1, 15),
        ("farmacie-private-h121", "Q2", 1, 90),
        ("farmacie-private-h121", "1", 300, 90),
        ("farmacie-private-h121", "2", 60, 60),
        ("farmacie-private-h121", "4", 121, 45),
        ("farmacie-private-h121", "6", 1, 15),
        ("radiotelevisive-radiofonico", "6", 1, 90),
        ("radiotelevisive-radiofonico", "4", 1, 60),
        ("radiotelevisive-radiofonico", "3", 300, 45),
        ("radiotelevisive-radiofonico", "1", 1, 21),
    ],
)
@pytest.mark.parametrize("cause", [_D, _R])
def test_the_calendar_days_from_the_1st_or_the_16th(
    ccnl_id: str, level: str, service: int, days: int, cause: TerminationCause
) -> None:
    """Calendar days alike for either cause, from the 1st or the 16th."""
    rules = _notice(ccnl_id)
    band = rules.band(level, cause, service)

    assert band is not None
    assert (band.months, band.days, band.indemnity_months) == (0, days, None)
    assert rules.starts.value == "first_or_sixteenth"


@pytest.mark.parametrize(
    "ccnl_id",
    [
        "dirigenza-sanitaria-area-sanita-aran",
        "dirigenza-sanitaria-medico-veterinaria-aran",
    ],
)
@pytest.mark.parametrize(
    ("service", "months", "days", "indemnity"),
    [
        (1, 8, 0, "8"),
        (29, 8, 0, "8"),
        (30, 8, 15, "8.5"),
        (60, 8, 45, "9.5"),
        (113, 8, 105, "11.5"),
        (114, 12, 0, "12"),
        (400, 12, 0, "12"),
    ],
)
def test_the_dirigenti_grow_by_fifteen_days_a_year(
    ccnl_id: str, service: int, months: int, days: int, indemnity: str
) -> None:
    """A part year of six months or more counts as a year; 3 months to resign."""
    rules = _notice(ccnl_id)
    band = rules.band("DIRIGENTE", _D, service)
    resign = rules.band("DIRIGENTE", _R, service)

    assert band is not None
    assert resign is not None
    assert (band.months, band.days, band.indemnity_months) == (
        months,
        days,
        Decimal(indemnity),
    )
    assert (resign.months, resign.days) == (3, 0)
    assert rules.starts.value == "first_or_sixteenth"


@pytest.mark.parametrize(
    ("ccnl_id", "level"),
    [
        ("anas", "B1"),
        ("poste-italiane-k700", "D"),
        ("universita-aran", "COLLABORATORE"),
    ],
)
@pytest.mark.parametrize(
    ("service", "months"), [(1, 2), (60, 2), (61, 3), (120, 3), (121, 4)]
)
def test_two_three_or_four_months_on_a_dismissal(
    ccnl_id: str, level: str, service: int, months: int
) -> None:
    """Two months up to five years, three up to ten, then four."""
    rules = _notice(ccnl_id)
    band = rules.band(level, _D, service)

    assert band is not None
    assert (band.months, band.days) == (months, 0)
    assert rules.starts.value == "first_or_sixteenth"


def test_the_resignation_is_left_to_the_caller() -> None:
    """No resignation band: the caller states the notice the worker gave."""
    assert _notice("anas").band("B1", _R, 61) is None


@pytest.mark.parametrize(
    ("service", "months", "days"),
    [(1, 1, 0), (60, 1, 0), (61, 1, 15), (120, 1, 15), (121, 2, 0)],
)
def test_the_university_halves_the_notice_of_a_resignation(
    service: int, months: int, days: int
) -> None:
    """CCNL 16 October 2008 p. 32: half of two, three and four months."""
    band = _notice("universita-aran").band("COLLABORATORE", _R, service)

    assert band is not None
    assert (band.months, band.days) == (months, days)


@pytest.mark.census("poste-italiane-k700")
@pytest.mark.parametrize(
    ("service", "months", "days"),
    [(1, 1, 0), (60, 1, 0), (61, 1, 15), (120, 1, 15), (121, 2, 0)],
)
def test_poste_halves_the_notice_of_a_resignation(
    service: int, months: int, days: int
) -> None:
    """Poste art. 83: half the dismissal notice, a month and a half for 3."""
    band = _notice("poste-italiane-k700").band("D", _R, service)

    assert band is not None
    assert (band.months, band.days) == (months, days)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "service", "cause", "months"),
    [
        ("consorzi-agrari-assocap", "Q", 60, _D, 2),
        ("consorzi-agrari-assocap", "6", 61, _D, 3),
        ("formazione-professionale", "I", 1, _D, 3),
        ("formazione-professionale", "IV", 1, _R, 2),
        ("formazione-professionale", "V", 1, _R, 3),
        ("scuole-private-laiche-aninsei", "II", 120, _R, 1),
        ("scuole-private-laiche-aninsei", "I", 121, _D, 2),
        ("scuole-private-laiche-aninsei", "VII", 1, _D, 3),
        ("scuole-private-laiche-aninsei", "VIII_B", 1, _R, 4),
        ("trasporto-ferroviario-agens", "Q1", 1, _R, 4),
        ("trasporto-ferroviario-agens", "C1", 300, _D, 3),
        ("trasporto-ferroviario-agens", "F1", 1, _D, 2),
    ],
)
def test_the_tables_in_months(
    ccnl_id: str,
    level: str,
    service: int,
    cause: TerminationCause,
    months: int,
) -> None:
    """Whole months, the indemnity in as many monthly pays."""
    band = _notice(ccnl_id).band(level, cause, service)

    assert band is not None
    assert (band.months, band.days, band.indemnity_months) == (
        months,
        0,
        Decimal(months),
    )


def test_the_consorzi_agrari_count_from_the_1st_or_the_16th_into_the_tfr() -> None:
    """Art. 47 c. 6, from the middle or the end of each month."""
    rules = _notice("consorzi-agrari-assocap")

    assert (rules.starts.value, rules.tfr_base) == ("first_or_sixteenth", True)


@pytest.mark.census("cemento-calce-gesso-industria")
@pytest.mark.parametrize(
    ("level", "service", "months", "days"),
    [
        ("AE1", 60, 0, 15),
        ("AQ2", 61, 1, 0),
        ("AQ1", 121, 1, 15),
        ("AS2", 60, 0, 30),
        ("AC3", 120, 2, 0),
        ("AS1", 121, 3, 0),
        ("AD3", 1, 0, 60),
        ("AD1", 61, 3, 0),
        ("AD2", 121, 4, 0),
    ],
)
def test_the_cemento_areas(level: str, service: int, months: int, days: int) -> None:
    """By area and service, from the day after; the indemnity on its days."""
    rules = _notice("cemento-calce-gesso-industria")
    band = rules.band(level, _D, service)

    assert band is not None
    assert (band.months, band.days, band.indemnity_months) == (months, days, None)
    assert rules.starts.value == "day_after"


@pytest.mark.parametrize(
    ("ccnl_id", "level", "service", "cause", "months", "days", "category"),
    [
        # AFAM, Funzioni centrali and locali, Sanità: 2, 3, 4 months by
        # service up to five years, up to ten, over ten.
        ("afam-aran", "ASSISTENTE", 60, _D, 2, 0, None),
        ("afam-aran", "FUNZIONARIO", 121, _R, 4, 0, None),
        ("funzioni-centrali-aran", "FUNZIONARI", 61, _D, 3, 0, None),
        # Funzioni Centrali, c209278 art. 28(2) p. 44: half for resignation.
        ("funzioni-centrali-aran", "OPERATORI", 60, _R, 1, 0, None),
        ("funzioni-centrali-aran", "OPERATORI", 61, _R, 1, 15, None),
        ("funzioni-centrali-aran", "OPERATORI", 121, _R, 2, 0, None),
        ("funzioni-locali-aran", "ISTRUTTORI", 121, _D, 4, 0, None),
        ("sanita-aran", "OPERATORI", 120, _D, 3, 0, None),
        ("sanita-aran", "OPERATORI", 120, _R, 1, 15, None),
        # Logistica art. 36: Q 2m15d up to five years, the other impiegati
        # levels 1m15d past five and up to ten.
        ("logistica-trasporto-confetra", "Q", 60, _D, 2, 15, _QUADRO),
        ("logistica-trasporto-confetra", "3", 61, _D, 1, 15, _IMPIEGATO),
        # Concia art. 83: group-3 operai 6 days up to 12 months, then 15.
        ("concia-unic", "C1", 12, _R, 0, 6, _OPERAIO),
        ("concia-unic", "E2", 13, _D, 0, 15, _OPERAIO),
        ("concia-unic", "B2", 121, _D, 4, 0, _IMPIEGATO),
        # Impiegati tecnici agricoli: two months to resign up to level 3.
        ("impiegati-tecnici-agricoli", "2", 1, _R, 2, 0, _IMPIEGATO),
    ],
)
def test_the_second_batch_of_tables(
    ccnl_id: str,
    level: str,
    service: int,
    cause: TerminationCause,
    months: int,
    days: int,
    category: WorkerCategory | None,
) -> None:
    """The band of the level, cause, service and category."""
    band = _notice(ccnl_id).band(level, cause, service, category)

    assert band is not None
    assert (band.months, band.days) == (months, days)


@pytest.mark.parametrize(
    ("slug", "term"),
    [("funzioni-centrali-aran", (1, 15, 1)), ("funzioni-locali-aran", (3, 0, 2))],
)
def test_the_public_resignation_halves_the_middle_band(
    slug: str, term: tuple[int, int, int]
) -> None:
    """Both public agreements: half the three-month term of the dismissal."""
    band = _notice(slug).band("OPERATORI", _R, 61)
    assert band is not None
    assert (band.months, band.days, band.notice_divisor) == term


def test_the_logistica_operai_levels_take_no_impiegato_band() -> None:
    """Levels 4J and 6 hold operai only (art. 6)."""
    rules = _notice("logistica-trasporto-confetra")
    assert rules.band("6", _D, 61, _IMPIEGATO) is None


@pytest.mark.parametrize(
    ("ccnl_id", "level", "service", "cause", "months", "days", "category"),
    [
        # Radiotelevisive televisivo art. 64: calendar days by level.
        ("radiotelevisive-televisivo", "9", 1, _R, 0, 180, None),
        ("radiotelevisive-televisivo", "4", 1, _D, 0, 60, None),
        # Enti di ricerca: 2, 3, 4 months on a dismissal.
        ("enti-ricerca-aran", "VII", 121, _D, 4, 0, None),
        # OOSS: 50, 55, 60 days for level I, 20, 25, 30 for V and VI.
        ("ooss-unsic-confsal", "1", 61, _D, 0, 55, None),
        ("ooss-unsic-confsal", "6", 121, _D, 0, 30, None),
        # Operai agricoli art. 77: 2 months to dismiss, 1 to resign.
        ("operai-agricoli-florovivaisti", "Area2", 1, _D, 2, 0, _OPERAIO),
        ("operai-agricoli-florovivaisti", "Area1", 300, _R, 1, 0, _OPERAIO),
    ],
)
def test_the_third_batch_of_tables(
    ccnl_id: str,
    level: str,
    service: int,
    cause: TerminationCause,
    months: int,
    days: int,
    category: WorkerCategory | None,
) -> None:
    """The band of the level, cause, service and category."""
    band = _notice(ccnl_id).band(level, cause, service, category)

    assert band is not None
    assert (band.months, band.days) == (months, days)


@pytest.mark.parametrize(
    "ccnl_id", ["ooss-unsic-confsal", "operai-agricoli-florovivaisti"]
)
def test_a_notice_from_the_day_the_act_is_received(ccnl_id: str) -> None:
    """OOSS and Operai agricoli count the day of the act."""
    assert _notice(ccnl_id).starts.value == "same_day"


@pytest.mark.census("esercizi-cinematografici-anec")
def test_the_cinema_operai_levels_and_their_notice() -> None:
    """Esercizi cinematografici: levels 1 and A are operai (artt. 2-3), 15 days.

    Art. 48: impiegati of 5, 5S, D, C 1 month, 45 days, 2 months by service;
    quadri 2, 3, 4 months; operai 15 calendar days, from the middle or the
    end of the month.
    """
    ccnl = load_ccnl("esercizi-cinematografici-anec")
    rules = _notice("esercizi-cinematografici-anec")
    operaio = rules.band("A", _R, 300, _OPERAIO)
    impiegato = rules.band("D", _D, 61, _IMPIEGATO)

    assert {lv.code for lv in ccnl.levels if lv.category is _OPERAIO} == {"1", "A"}
    assert operaio is not None
    assert impiegato is not None
    assert (operaio.days, impiegato.months, impiegato.days) == (15, 0, 45)
    assert rules.starts.value == "first_or_sixteenth"
