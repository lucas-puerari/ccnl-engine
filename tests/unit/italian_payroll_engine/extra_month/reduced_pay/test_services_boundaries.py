"""Direct guards for optional reduced-pay clauses and calendar-day shares."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, MedicalVisitEvent
from italian_payroll_engine.extra_month.reduced_pay.services import (
    _absence_shares,
    _event_shares,
    _parental_shares,
    _sickness_shares,
    reduced_shares,
)
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode

_DAY = date(2026, 6, 1)


def _absence(**changes: object) -> AbsenceEvent:
    return AbsenceEvent(
        _DAY,
        hours=Decimal(8),
        reason="criminal_case_suspension",
        suspends_accrual=False,
        **changes,  # type: ignore[arg-type]
    )


def test_absence_guards_and_known_half_share() -> None:
    """School 2007 art. 80(6), p. 73: EUR 100 rateo loses EUR 1.67 per day."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    work = ccnl.work_rules
    assert work is not None
    event = _absence()
    assert _event_shares(ccnl.model_copy(update={"work_rules": None}), event) == {}
    assert _absence_shares(ccnl.model_copy(update={"work_rules": None}), event) == {}
    assert _absence_shares(ccnl, replace(event, suspends_accrual=True)) == {}
    assert _absence_shares(ccnl, replace(event, reason=None)) == {}
    assert (
        _absence_shares(
            ccnl.model_copy(
                update={
                    "work_rules": work.model_copy(
                        update={"absence_rules": None, "criminal_suspension": None}
                    )
                }
            ),
            event,
        )
        == {}
    )
    assert _absence_shares(ccnl, event, "ASSISTENTE") == {_DAY: Decimal("0.5")}
    assert _absence_shares(ccnl, event, "DOCENTE_SECONDARIA") == {}
    named = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "criminal_suspension": None,
                    "absence_rules": SimpleNamespace(reasons=()),
                }
            )
        }
    )
    assert _absence_shares(named, event) == {}
    assert _event_shares(ccnl, MedicalVisitEvent(_DAY)) == {}
    assert reduced_shares(ccnl, (event, event), "ASSISTENTE") == {_DAY: Decimal("0.5")}
    without_clause = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"thirteenth_reduced_pay": None}
            )
        }
    )
    assert reduced_shares(without_clause, (event,)) == {}


def test_sickness_exemptions_and_missing_band() -> None:
    """School 2007 art. 17, p. 27: day 271 is paid at 90%."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    work = ccnl.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    episode = SicknessEpisode("one", date(2026, 1, 1), date(2026, 12, 31))
    assert _sickness_shares(ccnl, episode, (episode,))[date(2026, 9, 28)] == Decimal(
        "0.9"
    )
    assert reduced_shares(ccnl, (episode,))[date(2026, 9, 28)] == Decimal("0.9")
    cumulation = work.sickness_rules.cumulation
    assert cumulation is not None
    band = cumulation.bands[0]
    full_step = band.steps[0].model_copy(update={"integration_rate": Decimal(1)})
    full_band = band.model_copy(update={"steps": (full_step, *band.steps[1:])})
    full = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "sickness_rules": work.sickness_rules.model_copy(
                        update={
                            "cumulation": cumulation.model_copy(
                                update={"bands": (full_band,)}
                            )
                        }
                    )
                }
            )
        }
    )
    assert date(2026, 9, 28) not in _sickness_shares(full, episode, (episode,))
    assert (
        _sickness_shares(ccnl, replace(episode, service_cause=True), (episode,)) == {}
    )
    assert (
        _sickness_shares(ccnl, replace(episode, serious_illness=True), (episode,)) == {}
    )
    empty = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"sickness_rules": None})}
    )
    assert _sickness_shares(empty, episode, (episode,)) == {}


def test_parental_fallback_and_missing_clause() -> None:
    """The parental days of the school ruleset paid at 80%: EUR 80 of EUR 100."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    leave = ParentalLeaveEvent(
        _DAY,
        date(2026, 6, 30),
        date(2026, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
        protection_ended_on=date(2026, 2, 1),
        topped_up_days_before=30,
    )
    assert _parental_shares(ccnl, leave)[_DAY] == Decimal("0.8")
    without = ccnl.model_copy(update={"work_rules": None})
    assert _parental_shares(without, leave)[_DAY] < Decimal(1)
    assert _event_shares(ccnl, leave)[_DAY] == Decimal("0.8")


_HEALTH = load_ccnl("sanita-aran")
_YEAR = SicknessEpisode("year", date(2026, 1, 1), date(2026, 12, 31))


def test_therapy_days_are_paid_whole_and_out_of_the_count() -> None:
    """Art. 41, p. 61: with one day of therapy the 271st is 29 September."""
    therapy = replace(
        _YEAR, excluded_comporto_days=(date(2026, 2, 2), date(2026, 10, 5))
    )

    shares = _sickness_shares(_HEALTH, therapy, (therapy,))

    assert min(shares) == date(2026, 9, 29)
    assert date(2026, 10, 5) not in shares


def test_a_service_cause_past_the_comporto_keeps_no_pay() -> None:
    """Whole for eighteen months, 540 days; nothing from 25 June 2027."""
    episode = replace(_YEAR, service_cause=True, ended_on=date(2027, 6, 25))

    shares = _sickness_shares(_HEALTH, episode, (episode,))

    assert shares == {date(2027, 6, 25): Decimal(0)}


def test_a_serious_illness_without_a_clause_of_its_own_follows_the_bands() -> None:
    """The therapy days are whole by date, the others are ordinary sickness."""
    episode = replace(_YEAR, serious_illness=True)

    assert min(_sickness_shares(_HEALTH, episode, ())) == date(2026, 9, 28)


def test_illnesses_of_earlier_runs_fill_the_bands() -> None:
    """300 days recorded in 2025: each of ten days of 2026 is paid 90%.

    The entry of the recorded illness that ends first adds nothing.
    """
    recorded = SicknessEpisode("old", date(2025, 2, 1), date(2025, 11, 27))
    partly = replace(recorded, ended_on=date(2025, 3, 1))
    episode = SicknessEpisode("new", date(2026, 6, 1), date(2026, 6, 10))

    shares = _sickness_shares(_HEALTH, episode, (episode,), None, (recorded, partly))

    assert set(shares.values()) == {Decimal("0.9")}
    assert len(shares) == 10


def test_the_bands_of_a_fixed_term_follow_its_length() -> None:
    """Art. 51 c. 1 b), p. 74: twelve months give 180 days whole, 60 at 90%.

    270 x 360 / 540 and 360 x 360 / 540; 365 days worked before pay no more
    than the twelve months.
    """
    worker = SicknessWorker(
        hired_on=date(2026, 1, 1), fixed_term=True, contract_months=12
    )
    episode = replace(_YEAR, prior_worked_days=365)

    shares = _sickness_shares(_HEALTH, episode, (episode,), worker)

    assert min(shares) == date(2026, 6, 30)
    assert shares[date(2026, 8, 28)] == Decimal("0.9")
    assert shares[date(2026, 8, 29)] == Decimal("0.5")
    assert shares[date(2026, 12, 26)] == Decimal("0.5")
    assert shares[date(2026, 12, 27)] == Decimal(0)


def test_the_months_of_an_illness_count_across_its_relapse() -> None:
    """Health managers, 2019-2021 art. 38, p. 67: the tenth month is at 90%."""
    ccnl = load_ccnl("dirigenza-sanitaria-area-sanita-aran")
    first = SicknessEpisode("first", date(2026, 1, 1), date(2026, 9, 27))
    relapse = SicknessEpisode(
        "again", date(2026, 10, 1), date(2026, 10, 3), relapse_of="first"
    )

    assert _sickness_shares(ccnl, relapse, (first, relapse)) == dict.fromkeys(
        (date(2026, 10, day) for day in (1, 2, 3)), Decimal("0.9")
    )
