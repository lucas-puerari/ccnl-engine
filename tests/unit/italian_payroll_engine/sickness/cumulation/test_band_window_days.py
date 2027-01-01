"""Autostrade art. 21 c. 8: the sickness of the 547 days before the day.

"si terrà conto delle assenze complessivamente verificatesi nei 547 giorni
continuativi precedenti ogni ultimo episodio morboso": the window is counted
back from the day, that day included.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)
_CUMULATION = SicknessCumulation(
    window_years=2,
    reduced_integration_rate=Decimal("0.75"),
    bands=(
        SicknessSeniorityBand(
            seniority_months_from=0,
            full_pay_days=183,
            comporto_days=365,
            window_days=547,
        ),
    ),
)
_RULES = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    net_basis=False,
    cumulation=_CUMULATION,
)
_WORKER = SicknessWorker(
    seniority=SeniorityFact(12, date(2026, 1, 1), SenioritySource.PAYSLIP)
)
_DAY = date(2026, 6, 1)


def _treatment(earlier: SicknessEpisode) -> CumulativeTreatment:
    episode = SicknessEpisode("e", _DAY, _DAY + timedelta(days=9))
    return CumulativeTreatment(_RULES, _CUMULATION, episode, (earlier,), _WORKER)


def test_the_window_starts_546_days_before_the_day() -> None:
    """The day and the 546 before it are the 547 days."""
    first = _treatment(SicknessEpisode("a", date(2025, 1, 1), date(2025, 1, 2)))
    assert first.window_first(_DAY) == _DAY - timedelta(days=546)


def test_a_day_in_the_window_counts_one_out_of_it_not() -> None:
    """An illness ending on the first day of the window counts one day."""
    start = _DAY - timedelta(days=546)
    inside = _treatment(SicknessEpisode("a", start - timedelta(days=4), start))
    outside = _treatment(
        SicknessEpisode("a", start - timedelta(days=5), start - timedelta(days=1))
    )
    assert inside.window_days(_DAY) == outside.window_days(_DAY) + 1


def test_episode_anchor_does_not_move_during_the_illness() -> None:
    """The oldest qualifying day stays in the count until the next episode."""
    first = _DAY - timedelta(days=546)
    rolling = _treatment(SicknessEpisode("a", first, first))
    anchored = replace(
        rolling,
        cumulation=rolling.cumulation.model_copy(
            update={
                "episode_window_provenance": RuleProvenance(
                    status=ProvenanceStatus.ASSUMED
                )
            }
        ),
    )
    next_day = _DAY + timedelta(days=1)
    assert rolling.window_first(next_day) == first + timedelta(days=1)
    assert anchored.window_first(next_day) == first
    assert anchored.window_days(next_day) == rolling.window_days(next_day) + 1
