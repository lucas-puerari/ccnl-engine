"""Annual full-pay clock boundaries and per-episode replay."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock, call

import pytest

from italian_payroll_engine.sickness.cumulation.restart.annual import rules
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )

_JAN1, _JAN2 = date(2026, 1, 1), date(2026, 1, 2)
_FEB1, _FEB2 = date(2026, 2, 1), date(2026, 2, 2)


@pytest.mark.parametrize(
    ("full", "cap", "exhausted"), [(1, 2, True), (2, 1, True), (2, 3, False)]
)
def test_the_clock_records_the_end_of_either_full_pay_budget(
    full: int, cap: int, exhausted: bool
) -> None:
    """The chain limit or annual budget alone can end the full-pay interval."""
    clock = rules._Clock()
    assert clock.count(_JAN1, _JAN1, full, cap) == 1
    assert clock.last_full_end == (_JAN1 if exhausted else None)
    assert clock.count(_JAN2, _JAN1, full, cap) == (3 if cap == 1 else 2)
    clock.restart()
    assert not clock.active
    assert clock.last_full_end is None
    assert clock.full_by_year[2026] == min(full, cap, 2)


@pytest.mark.parametrize(
    ("well", "since_full", "last_full", "day", "expected"),
    [
        (1, None, None, _FEB1, False),
        (1, None, None, _FEB2, True),
        (None, 1, _JAN1, _FEB1, True),
        (None, 1, None, _FEB1, False),
    ],
)
def test_a_restart_can_begin_on_the_first_eligible_day(
    well: int | None,
    since_full: int | None,
    last_full: date | None,
    day: date,
    expected: bool,
) -> None:
    """Well time starts the day after the absence, full-pay time on its end."""
    cumulation = cast(
        "SicknessCumulation",
        SimpleNamespace(
            restart_after_well_months=well,
            restart_after_full_pay_months=since_full,
        ),
    )
    clock = rules._Clock(last_full_end=last_full)
    assert clock.starts_anew(cumulation, day, _JAN1) is expected


def test_annual_replay_skips_an_uncapped_band_without_stopping(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An uncapped January day leaves February's first day unconsumed."""
    prior = SicknessEpisode("prior", _JAN1, _JAN1)
    current = SicknessEpisode("sample", _FEB1, _FEB2)
    bands = Mock(
        side_effect=[
            SimpleNamespace(annual_full_pay_days=None),
            SimpleNamespace(annual_full_pay_days=1, full_pay_days=2),
        ]
    )
    restart = Mock(return_value=set())
    treatment = cast(
        "CumulativeTreatment",
        SimpleNamespace(
            earlier=(prior,),
            episode=current,
            band_on=bands,
            cumulation=SimpleNamespace(hospital_restart_day=None),
            window_first=lambda _: _JAN1,
        ),
    )
    monkeypatch.setattr(rules, "hospital_restart_dates", restart)
    assert rules.annual_restart_counts(treatment) == {_FEB1: 1, _FEB2: 3}
    assert bands.call_args_list == [call(_JAN1), call(_FEB1)]
    restart.assert_not_called()
