"""Polizia di Stato: the aspettativa per infermità of D.P.R. 3/1957.

Art. 68: "non può protrarsi per più di diciotto mesi"; "l'intero
stipendio per i primi dodici mesi ed alla metà, di esso per il restante
periodo".  Art. 70: two periods "si sommano, agli effetti della
determinazione del limite massimo di durata [...] quando tra essi non
interceda un periodo di servizio attivo superiore a tre mesi".  The bundle
reads twelve and eighteen months as 366 and 549 days and three months as
90 days; the pay starts anew with each episode.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode

_WORK = load_ccnl("forze-polizia-ordinamento-civile").work_rules
assert _WORK is not None
_RULES = _WORK.sickness_rules
_ONE, _HALF = Decimal(1), Decimal("0.5")


def _treatment(
    start: date, days: int, *earlier: SicknessEpisode
) -> CumulativeTreatment:
    assert _RULES is not None
    assert _RULES.cumulation is not None
    episode = SicknessEpisode("e", start, start + timedelta(days=days - 1))
    return CumulativeTreatment(_RULES, _RULES.cumulation, episode, earlier)


def _day(treatment: CumulativeTreatment, nth: int) -> tuple[bool, Decimal]:
    day = treatment.episode.started_on + timedelta(days=nth - 1)
    result = treatment.day(nth, day)
    return result.beyond_comporto, result.rate


def test_one_aspettativa_full_half_then_past_the_comporto() -> None:
    """Days 1-366 in full, 367-549 at half pay, day 550 past the comporto."""
    treatment = _treatment(date(2026, 1, 1), 600)
    assert _day(treatment, 366) == (False, _ONE)
    assert _day(treatment, 367) == (False, _HALF)
    assert _day(treatment, 549) == (False, _HALF)
    assert _day(treatment, 550)[0]
    assert treatment.first_reduced() == date(2026, 1, 1) + timedelta(days=366)


def test_a_later_aspettativa_is_paid_in_full_but_sums_the_comporto() -> None:
    """400 days sick, 60 days of service, then sick again.

    The chain holds 400 days: the new episode is paid in full from its
    first day (its own twelve months), and its day 149 is the 549th of the
    chain, day 150 past the comporto.
    """
    earlier = SicknessEpisode("a", date(2025, 1, 1), date(2026, 2, 4))
    assert earlier.days == 400
    treatment = _treatment(date(2026, 4, 6), 200, earlier)
    assert _day(treatment, 1) == (False, _ONE)
    assert _day(treatment, 149) == (False, _ONE)
    assert _day(treatment, 150)[0]
    assert treatment.chain_days(date(2026, 4, 6)) == 1
    assert treatment.first_reduced() == date(2026, 4, 6) + timedelta(days=366)


def test_ninety_days_of_service_start_a_new_chain() -> None:
    """89 days of service keep the chain, 90 days break it."""
    earlier = SicknessEpisode("a", date(2025, 1, 1), date(2026, 2, 4))
    kept = _treatment(date(2026, 2, 5) + timedelta(days=89), 200, earlier)
    broken = _treatment(date(2026, 2, 5) + timedelta(days=90), 200, earlier)
    assert _day(kept, 150)[0]
    assert not _day(broken, 150)[0]
    assert kept.chain[0] == 400
    assert broken.chain[0] == 0
