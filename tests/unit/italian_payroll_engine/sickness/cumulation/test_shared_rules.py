"""Direct checks of the shared sickness and injury economic window."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.shared.rules import shared_injury_rules
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.shared.rules import absence_days
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_JANUARY = date(2026, 1, 1)
_AUGUST = date(2026, 8, 3)
_FRIDAY = date(2026, 8, 7)
_HALF = Decimal("0.5")
_ONE = Decimal(1)
_INJURY = InjuryRules(
    provenance=RuleProvenance.model_validate({
        "status": "missing",
        "note": "Test rule",
    }),
    integration_bands=(
        InjuryIntegrationBand(day_from=1, rate=_ONE),
        InjuryIntegrationBand(day_from=184, rate=_HALF),
    ),
)


def _cumulation(shared: bool) -> SicknessCumulation:
    return SicknessCumulation.model_validate({
        "window_years": 1,
        "share_with_injury": shared,
        "reduced_integration_rate": "0.5",
        "bands": [
            {"seniority_months_from": 0, "full_pay_days": 183, "comporto_days": 365}
        ],
    })


def _sickness(cumulation: SicknessCumulation) -> SicknessRules:
    return SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        cumulation=cumulation,
    )


def test_absence_days_uses_distinct_dates_inside_the_bounds() -> None:
    """Overlapping spans share days, and future and older dates do not count."""
    first, last = date(2026, 8, 5), date(2026, 8, 8)
    assert (
        absence_days(
            ((_JANUARY, _JANUARY), (_AUGUST, _FRIDAY), (_FRIDAY, date(2026, 8, 10))),
            first,
            last,
        )
        == 4
    )
    assert absence_days((), first, last) == 0


@pytest.mark.parametrize(
    ("shared", "year_start", "expected"),
    [(False, None, 1), (True, None, 184), (True, 7, 4)],
)
def test_economic_window_counts_injuries_only_when_enabled(
    shared: bool, year_start: int | None, expected: int
) -> None:
    """The injury used 183 days after 1 January, three of them in July."""
    cumulation = _cumulation(shared)
    if year_start is not None:
        band = cumulation.bands[0].model_copy(
            update={"pay_year_start_month": year_start}
        )
        cumulation = cumulation.model_copy(update={"bands": (band,)})
    treatment = CumulativeTreatment(
        _sickness(cumulation),
        cumulation,
        SicknessEpisode("sick", _FRIDAY, _FRIDAY),
        (),
        SicknessWorker(injury_spans=((_JANUARY, date(2026, 7, 3)),)),
    )
    assert treatment._pay_window_days(_FRIDAY) == expected
    assert treatment.comporto_count(_FRIDAY) == 1


def test_shared_injury_rules_preserve_an_unconfigured_injury() -> None:
    """No bands or no common window leaves the injury rule alone."""
    span = _AUGUST, _FRIDAY
    assert shared_injury_rules(None, SicknessTerms(), _AUGUST, span, 3) is None
    assert shared_injury_rules(_INJURY, SicknessTerms(), _AUGUST, span, 3) is _INJURY
    sick = SickPayRules(load_sick_pay_rates(), True, _sickness(_cumulation(False)))
    assert (
        shared_injury_rules(_INJURY, SicknessTerms(rules=sick), _AUGUST, span, 3)
        is _INJURY
    )
    no_bands = _INJURY.model_copy(update={"integration_bands": ()})
    assert (
        shared_injury_rules(no_bands, SicknessTerms(rules=sick), _AUGUST, span, 3)
        is no_bands
    )


def test_shared_injury_rules_change_band_during_an_injury() -> None:
    """181 previous days leave two whole days; the third and fourth are half."""
    sick = SickPayRules(load_sick_pay_rates(), True, _sickness(_cumulation(True)))
    history = SicknessHistory((SicknessEpisode("prior", _JANUARY, date(2026, 6, 30)),))
    rules = shared_injury_rules(
        _INJURY,
        SicknessTerms(rules=sick, history=history),
        _AUGUST,
        (_AUGUST, _FRIDAY),
        3,
    )
    assert rules is not None
    assert [(b.day_from, b.rate) for b in rules.integration_bands] == [
        (1, _ONE),
        (3, _HALF),
    ]
    assert rules.waiting_shares == (_ONE, _ONE, _HALF)
