"""Direct checks of the hospital-relapse job protection window."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.paid.models import AbsenceReason
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.extended.relapse.rules import (
    relapse_protection,
)
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_DAY = date(2026, 3, 10)
_END = _DAY + timedelta(days=4)
_LIMIT = 540


def _treatment() -> CumulativeTreatment:
    """Construct an admission covering day 540 of prior plus present illness.

    Returns:
        The treatment of the certified prolonged relapse of interest.
    """
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    prior = SicknessEpisode(
        "prior", _DAY - timedelta(days=546), _DAY - timedelta(days=8)
    )
    illness = SicknessEpisode(
        "relapse",
        _DAY,
        _END,
        relapse_of="prior",
        serious_illness=True,
        hospital_stays=((_DAY, _END - timedelta(days=1)),),
    )
    return CumulativeTreatment(
        rules, rules.cumulation, illness, (prior,), SicknessWorker()
    )


def test_relapse_extends_job_protection_even_after_discharge() -> None:
    """The stay covered day 540 before ending; the protection gained persists."""
    treatment = _treatment()
    assert relapse_protection(treatment, _END, _LIMIT) == 60
    assert not relapse_protection(treatment, _DAY - timedelta(days=1), _LIMIT)
    for fact in (
        {"relapse_of": None},
        {"serious_illness": False},
        {"hospital_stays": ()},
        {"hospital_stays": ((_DAY + timedelta(days=1), _END),)},
    ):
        other = replace(treatment, episode=replace(treatment.episode, **fact))
        assert relapse_protection(other, _END, _LIMIT) == 0
    ordinary = replace(
        treatment,
        cumulation=treatment.cumulation.model_copy(update={"hospital_relapse": None}),
    )
    assert not relapse_protection(ordinary, _END, _LIMIT)


def test_the_approved_unpaid_span_needs_suspended_accrual() -> None:
    """A 90-day limit is meaningful on approved leave, not free overtime hours."""
    work = load_ccnl("sanita-privata-aiop-aris").work_rules
    assert work is not None
    assert work.absence_rules is not None
    reason = next(
        r
        for r in work.absence_rules.reasons
        if r.reason == "hospital_relapse_unpaid_leave"
    )
    assert reason.longest_days == 90
    with pytest.raises(
        ValidationError, match="requires paid leave or suspended accrual"
    ):
        AbsenceReason.model_validate({
            **reason.model_dump(),
            "suspends_accrual": False,
            "hourly_base": True,
        })
