"""Hospital exclusions at continuous-event, length and renewal boundaries."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

from italian_payroll_engine.sickness.comporto.models import HospitalComportoRule
from italian_payroll_engine.sickness.cumulation.events import rules
from italian_payroll_engine.sickness.cumulation.limits import rules as limits
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    import pytest


def _jan(day: int) -> date:
    return date(2026, 1, day)


def _days(first: date, last: date) -> int:
    return (last - first).days + 1


def _cumulation(rule: HospitalComportoRule | None) -> SicknessCumulation:
    return SicknessCumulation(
        window_years=1,
        reduced_integration_rate=Decimal(".5"),
        bands=(
            SicknessSeniorityBand(
                seniority_months_from=0, full_pay_days=10, comporto_days=30
            ),
        ),
        hospital_comporto=rule,
    )


def test_suspension_merges_only_adjacent_stays_and_stops_at_onset_cap() -> None:
    """Two-day stays do not qualify; adjacent stays of four days do, through day 9."""
    rule = HospitalComportoRule(more_than_days=2, max_days=9)
    episode = SicknessEpisode(
        "sample",
        _jan(1),
        _jan(12),
        hospital_stays=(
            (_jan(1), _jan(2)),
            (_jan(4), _jan(5)),
            (_jan(7), _jan(8)),
            (_jan(9), _jan(10)),
        ),
    )
    assert rules._suspension_dates(rule, [episode], _jan(1), _jan(12)) == {
        _jan(7),
        _jan(8),
        _jan(9),
    }


def test_a_new_hospital_suspension_can_start_exactly_on_the_anniversary() -> None:
    """The older event starts eligibility on 1 January; both endpoints include it."""
    old_day = date(2025, 1, 1)
    old = SicknessEpisode("old", old_day, old_day, excluded_comporto_days=(old_day,))
    new = SicknessEpisode("new", _jan(1), _jan(1), excluded_comporto_days=(_jan(1),))
    rule = HospitalComportoRule(
        more_than_days=2, max_days=9, once_from_onset=True, therapy_from_onset_days=1
    )
    assert (
        rules.hospital_left_out(
            _cumulation(rule), [old, new], _jan(1), _jan(1), serious=False, days=_days
        )
        == 1
    )


def test_per_event_hospital_threshold_counts_only_the_three_day_stay() -> None:
    """A stay of exactly two days does not count; a stay of three does."""
    rule = HospitalComportoRule(more_than_days=2, max_days=4, per_event=True)
    episode = SicknessEpisode(
        "sample",
        _jan(1),
        _jan(10),
        hospital_stays=(
            (_jan(1), _jan(2)),
            (_jan(5), _jan(7)),
        ),
    )
    days = Mock(side_effect=_days)
    assert (
        rules.hospital_left_out(
            _cumulation(rule), [episode], _jan(1), _jan(10), serious=False, days=days
        )
        == 3
    )
    days.assert_called_once_with(_jan(5), _jan(7))


def test_non_event_hospital_rule_receives_the_stated_day_counter(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The fallback reads the same counter and serious-illness fact."""
    delegate = Mock(return_value=4)
    monkeypatch.setattr(limits, "hospital_excluded", delegate)
    cumulation = _cumulation(None)
    episode = SicknessEpisode("sample", _jan(1), _jan(10))
    assert (
        rules.hospital_left_out(
            cumulation, [episode], _jan(1), _jan(10), serious=True, days=_days
        )
        == 4
    )
    delegate.assert_called_once_with(
        cumulation, [episode], _jan(1), _jan(10), serious=True, days=_days
    )


def test_a_sickness_within_the_window_of_another_does_not_end_the_count() -> None:
    """One suspension a year from the onset: June is protected, March next is not."""
    episodes = [
        SicknessEpisode(name, day, day, excluded_comporto_days=(day,))
        for name, day in (
            ("first", date(2025, 1, 10)),
            ("second", date(2025, 6, 10)),
            ("third", date(2026, 3, 10)),
        )
    ]
    rule = HospitalComportoRule(
        more_than_days=2, max_days=9, once_from_onset=True, therapy_from_onset_days=1
    )

    left_out = rules.hospital_left_out(
        _cumulation(rule),
        episodes,
        date(2025, 1, 1),
        date(2026, 3, 31),
        serious=False,
        days=_days,
    )

    assert left_out == 2
