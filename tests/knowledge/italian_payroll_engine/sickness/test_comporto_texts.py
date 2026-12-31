"""The comporto of several illnesses, read off the clause of each CCNL.

- CED Assoced (p. 96) and Scuole private laiche Aninsei (p. 71): 180 days
  "in un anno solare", counted over the calendar year.
- Ortofrutticoli (p. 17): 180 days "in un anno solare", which it defines as
  "365 giorni computati o dalla data del primo episodio morboso": a window
  of 12 months anchored on the first episode.
- Studi professionali (pp. 65-66): 180 days in the "anno solare" the CCNL
  defines as "un periodo di 365 giorni partendo a ritroso dell'ultimo
  evento morboso", the 12 months before the day.
- Multiservizi (p. 22): "12 mesi di assenza nell'arco di 36 mesi
  consecutivi", read as the 365 days of twelve calendar months;
  Cooperative sociali (p. 104): "12 mesi nell'arco dell'ultimo triennio",
  360 days of 30-day months.
- Laterizi (p. 9): "425 giorni (14 mesi) di calendario su 912 (30 mesi)".
- Agenzie di viaggio (p. 67), Industria turistica (p. 130) and Turismo
  Confesercenti (art. 177, p. 129): "centottanta
  giorni per anno, intendendosi per tale il periodo compreso tra il 1°
  gennaio e il 31 dicembre"; Fiori recisi (p. 33): "180 giorni in un anno
  solare".
- Funivie (pp. 25-26): 180 days, "nei ventiquattro mesi precedenti ogni
  nuovo ultimo episodio morboso".
- Alimentari PMI Unionalimentari (art. 36, p. 109): 180 days in the 17
  months before up to five years of seniority, 365 in the 24 months after.
- Formazione professionale (art. 50, p. 33): 18 months, summing "tutte le
  assenze per malattia intervenute nei tre anni precedenti", paid 100% for
  12 months and 75% for 6 more.
- Federcasa (art. 51, p. 47): 12 months, over "un arco temporale pari a tre
  anni" for a non-continuous absence, the hospital stays left out of the
  window only.
- Panificazione Assipan (p. 58): 180 days "anche in caso di diverse
  malattie, nei 12 mesi precedenti".
- Anaste (p. 52): more than 180 days "nell'arco del triennio precedente
  l'ultimo evento morboso".
- Uneba (p. 75): 365 days "nell'arco dell'ultimo triennio".
- The ARAN areas of the dirigenza: 18 months, summing "tutte le assenze per
  malattia intervenute nei tre anni precedenti l'ultimo episodio morboso".
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules


def _sickness(ccnl_id: str) -> SicknessRules:
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return work.sickness_rules


@pytest.mark.parametrize(
    "ccnl_id",
    [
        "ced-assoced",
        "scuole-private-laiche-aninsei",
        "agenzie-viaggio-fiavet",
        "industria-turistica-federturismo",
        "fiori-recisi-ancef",
        "turismo-confesercenti",
    ],
)
def test_the_comporto_of_the_calendar_year(ccnl_id: str) -> None:
    """180 days summed over the calendar year, no window."""
    rules = _sickness(ccnl_id)

    assert (rules.comporto_calendar_year, rules.max_duration_days) == (True, 180)
    assert not rules.comporto_windows


@pytest.mark.parametrize(
    ("ccnl_id", "months", "days"),
    [
        ("studi-professionali-confprofessioni", 12, 180),
        ("multiservizi-anip", 36, 365),
        ("multiservizi-cooperative-confapi", 36, 365),
        ("cooperative-sociali", 36, 360),
        ("funivie-anef", 24, 180),
        ("istituzioni-servizi-socio-assistenziali-anaste", 36, 270),
        ("uneba-uneba", 36, 365),
        ("dirigenza-funzioni-centrali-aran", 36, 540),
        ("dirigenza-funzioni-locali-aran", 36, 540),
        ("dirigenza-istruzione-ricerca-aran", 36, 540),
        ("dirigenza-sanitaria-area-sanita-aran", 36, 540),
        ("dirigenza-sanitaria-medico-veterinaria-aran", 36, 540),
    ],
)
def test_the_comporto_summed_over_a_window(
    ccnl_id: str, months: int, days: int
) -> None:
    """One window from the first month of service, not the calendar year."""
    rules = _sickness(ccnl_id)
    (window,) = rules.comporto_windows

    assert (window.seniority_months_from, window.window_months) == (0, months)
    assert window.comporto_days == days
    assert not rules.comporto_calendar_year


def test_assipan_adds_unpaid_disability_retention() -> None:
    """Art. 46: 180 days in 12 months and 60 additional unpaid days."""
    rules = _sickness("panificazione-assipan")
    cumulation = rules.cumulation
    assert cumulation is not None
    (band,) = cumulation.bands
    assert (cumulation.window_years, band.comporto_days) == (1, 180)
    extension = cumulation.disability
    assert extension is not None
    (disability,) = extension.bands
    assert disability.extra_days == 60
    assert extension.rate == Decimal(0)


def test_federcasa_leaves_the_hospital_stays_out_of_its_window() -> None:
    """12 months of one illness, 12 in three years without hospital days."""
    rules = _sickness("federcasa")
    (window,) = rules.comporto_windows

    assert rules.max_duration_days == 360
    assert (window.window_months, window.comporto_days) == (36, 360)
    assert window.hospital_excluded


def test_alimentari_pmi_widens_the_window_after_five_years() -> None:
    """Art. 36: 180 days in 17 months, 365 in 24 over five years.

    Summed over different illnesses; full net pay for 180 days, then half.
    """
    rules = _sickness("alimentari-pmi-unionalimentari")
    cumulation = rules.cumulation
    assert cumulation is not None

    assert [
        (b.seniority_months_from, b.window_months, b.comporto_days, b.full_pay_days)
        for b in cumulation.bands
    ] == [(0, 17, 180, 180), (60, 24, 365, 180)]
    assert cumulation.reduced_integration_rate == Decimal("0.5")
    assert rules.net_basis


@pytest.mark.census("formazione-professionale")
def test_formazione_pays_two_tiers_over_eighteen_months() -> None:
    """540 days of one illness and over three years; 100% then 75%."""
    rules = _sickness("formazione-professionale")
    (window,) = rules.comporto_windows

    assert (rules.max_duration_days, window.window_months) == (540, 36)
    assert window.comporto_days == 540
    assert [(t.month_from, t.month_until, t.integration_rate) for t in rules.tiers] == [
        (1, 13, Decimal(1)),
        (13, 19, Decimal("0.75")),
    ]


def test_orafi_ends_one_illness_before_the_three_years() -> None:
    """Art. 35, p. 61: 183, 244 or 305 days of one illness; 274, 365, 456."""
    rules = _sickness("orafi-argentieri-industria-federorafi")
    assert rules.cumulation is not None

    assert [
        (b.seniority_months_from, b.single_comporto_days, b.comporto_days)
        for b in rules.cumulation.bands
    ] == [(0, 183, 274), (60, 244, 365), (120, 305, 456)]


def test_metalmeccanica_cooperative_counts_three_years_like_federmeccanica() -> None:
    """Tit. VI Art. 2, pp. 123-125: 183/274/365 days, full pay 122/153/214."""
    rules = _sickness("metalmeccanica-cooperative")
    cumulation = rules.cumulation
    assert cumulation is not None

    assert (cumulation.window_years, cumulation.reset_after_days) == (3, 61)
    assert cumulation.reduced_integration_rate == Decimal("0.80")
    assert [
        (b.seniority_months_from, b.full_pay_days, b.comporto_days)
        for b in cumulation.bands
    ] == [(0, 122, 183), (36, 153, 274), (72, 214, 365)]


def test_alimentari_caps_a_fixed_term_comporto_at_four_months() -> None:
    """Art. 47, prima nota a verbale: 'limitata al periodo massimo di 4 mesi'."""
    cumulation = _sickness("alimentari-federalimentare").cumulation
    assert cumulation is not None

    assert cumulation.fixed_term_comporto_days == 120


@pytest.mark.census("ortofrutticoli-agrumari")
def test_ortofrutticoli_counts_the_year_from_the_first_episode() -> None:
    """180 days over 12 months anchored on the first episode, no calendar year."""
    rules = _sickness("ortofrutticoli-agrumari")

    assert not rules.comporto_calendar_year
    assert rules.max_duration_days == 180
    assert [
        (w.window_months, w.comporto_days, w.anchored) for w in rules.comporto_windows
    ] == [(12, 180, True)]
