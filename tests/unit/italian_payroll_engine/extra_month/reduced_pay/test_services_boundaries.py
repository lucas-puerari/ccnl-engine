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
    assert (
        _event_shares(ccnl.model_copy(update={"work_rules": None}), event, (event,))
        == {}
    )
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
    assert _event_shares(ccnl, MedicalVisitEvent(_DAY), ()) == {}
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
    assert _event_shares(ccnl, episode, (episode,))[date(2026, 9, 28)] == Decimal("0.9")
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
    assert _event_shares(ccnl, leave, (leave,))[_DAY] == Decimal("0.8")
