"""Direct checks of the hospital-relapse job protection window."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta

import pytest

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


@pytest.mark.parametrize(
    ("offset", "limit", "extra"),
    [
        (-1, 540, 0),
        (0, 539, 0),
        (0, 540, 60),
        (0, 541, 0),
        (1, 541, 60),
        (4, 543, 60),
        (4, 544, 0),
    ],
)
def test_switches_only_when_the_limit_is_reached_during_the_stay(
    offset: int, limit: int, extra: int
) -> None:
    """Both admission and discharge count, but days outside the stay do not."""
    assert (
        relapse_protection(_treatment(), _DAY + timedelta(days=offset), limit) == extra
    )
