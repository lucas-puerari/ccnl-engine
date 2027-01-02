"""The notice of the reduced days a worker with several dependants is paid more."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.cumulation.dependants.models import (
    DependantsRate,
)
from italian_payroll_engine.sickness.cumulation.dependants.rules import (
    dependants_notice,
)
from italian_payroll_engine.sickness.cumulation.results import CumulationReport
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_STEP = SicknessDayBand(day_from=541, day_until=901, integration_rate=Decimal(0))
_BAND = SicknessSeniorityBand(
    seniority_months_from=0,
    full_pay_days=180,
    comporto_days=540,
    serious_full_pay_days=540,
    serious_comporto_days=900,
    serious_steps=(_STEP,),
)
_RULE = SicknessCumulation(
    window_years=4,
    reduced_integration_rate=Decimal("0.5"),
    dependants_rate=DependantsRate(more_than=2, rate=Decimal("0.6")),
    bands=(_BAND,),
)
_ILL = SicknessEpisode("a", date(2026, 1, 1), date(2026, 9, 30))
_REDUCED = CumulationReport(
    band=_BAND,
    chain_days=600,
    window_days=600,
    reduced=True,
    seniority_reach=False,
    band_changes=False,
    history_reach=False,
    exemption_reach=False,
)


@pytest.mark.parametrize("serious", [None, False])
def test_the_dependants_not_stated_are_asked_without_blocking(
    *, serious: bool | None
) -> None:
    """Day 600 is at half: the steps are of a serious illness alone."""
    episode = replace(_ILL, serious_illness=serious)

    assert dependants_notice(episode, _REDUCED, _RULE) == CalculationIssue(
        code="sickness_dependants_unstated",
        message=(
            "sickness episode 'a': the reduced days are paid more with over 2 "
            "dependants; the ordinary rate is paid: state "
            "SicknessEpisode.dependants"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.FACT,
        fact="dependants",
        capability="sickness",
        blocks=False,
    )


@pytest.mark.parametrize(
    ("episode", "report", "rule"),
    [
        (_ILL, _REDUCED, None),
        (_ILL, _REDUCED, _RULE.model_copy(update={"dependants_rate": None})),
        (_ILL, replace(_REDUCED, reduced=False), _RULE),
        (replace(_ILL, dependants=0), _REDUCED, _RULE),
        (replace(_ILL, serious_illness=True), _REDUCED, _RULE),
    ],
    ids=["no-cumulation", "no-rule", "full-pay", "stated", "step"],
)
def test_nothing_is_asked_when_the_dependants_change_nothing(
    episode: SicknessEpisode, report: CumulationReport, rule: SicknessCumulation | None
) -> None:
    """Without the rule, without reduced days, once stated, on a step."""
    assert dependants_notice(episode, report, rule) is None
