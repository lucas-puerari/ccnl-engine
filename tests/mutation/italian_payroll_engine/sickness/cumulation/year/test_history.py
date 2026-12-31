"""When the sick days before the recorded history are asked.

An illness of 1 to 10 March 2026 under a comporto of 180 days in 365: the
365 days to 10 March begin on 11 March 2025, the 170 days that fill the
comporto end on 27 August 2025.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.sickness.comporto.models import ComportoWindow
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.history.rules import history_reach
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.integration.condition.models import CarenzaByEvent
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)
_MARCH = SicknessEpisode("march", date(2026, 3, 1), date(2026, 3, 10))
_WINDOW = ComportoWindow(
    seniority_months_from=0,
    window_months=12,
    comporto_days=180,
    serious_comporto_days=200,
    window_days=365,
)
_RULES = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    max_duration_days=200,
    comporto_windows=(_WINDOW,),
)
_EVENTS = CarenzaByEvent(from_event=3, rates=(Decimal("0.5"),))


def _reach(
    known: date | None,
    *,
    hired: date | None = None,
    rules: SicknessRules = _RULES,
    pattern: WorkPattern | None = None,
    serious: bool = False,
) -> bool:
    worker = SicknessWorker(
        known_from=known, hired_on=hired, work_pattern=pattern, week_days=5
    )
    episode = SicknessEpisode(
        "march", _MARCH.started_on, _MARCH.ended_on, serious_illness=serious
    )
    return history_reach(YearTreatment(rules, episode, (), worker, lambda _: _ONE))


@pytest.mark.parametrize(
    ("known", "hired", "asked"),
    [
        (None, None, False),
        (date(2025, 8, 28), None, False),
        (date(2025, 8, 29), None, True),
        (date(2026, 1, 1), date(2026, 1, 1), False),
        (date(2026, 1, 1), date(2025, 7, 15), False),
        (date(2026, 1, 1), date(2025, 7, 14), True),
    ],
    ids=["all", "170-days", "171-days", "hired-then", "hired-170", "hired-171"],
)
def test_the_days_asked_are_those_that_could_fill_the_comporto(
    known: date | None, hired: date | None, *, asked: bool
) -> None:
    """Ten days recorded and 170 not are 180; one more passes them."""
    assert _reach(known, hired=hired) is asked


def test_a_serious_illness_has_its_own_number() -> None:
    """190 days not recorded and ten are the 200 of the serious illness."""
    assert not _reach(date(2025, 9, 17), serious=True)
    assert _reach(date(2025, 9, 18), serious=True)


def test_the_lower_limit_of_one_illness_is_asked_too() -> None:
    """With 100 days for one illness, 90 not recorded are enough."""
    rules = _RULES.model_copy(update={"max_duration_days": 100})

    assert not _reach(date(2025, 6, 9), rules=rules)
    assert _reach(date(2025, 6, 10), rules=rules)


@pytest.mark.parametrize(
    "rules",
    [
        _RULES.model_copy(
            update={
                "comporto_windows": (
                    _WINDOW.model_copy(update={"hospital_excluded": True}),
                )
            }
        ),
        _RULES.model_copy(update={"excluded_treatment_days": True}),
    ],
    ids=["hospital", "treatment"],
)
def test_a_window_that_leaves_days_out_asks_any_day(rules: SicknessRules) -> None:
    """The 365 days to 1 March begin on 2 March 2025, or on the hire."""
    assert not _reach(date(2025, 3, 2), rules=rules)
    assert _reach(date(2025, 3, 3), rules=rules)
    assert not _reach(date(2025, 3, 3), hired=date(2025, 3, 3), rules=rules)


def test_a_count_from_new_year_asks_the_days_of_the_year() -> None:
    """The events of the year: known from 2 January, one could be missing."""
    rules = _RULES.model_copy(
        update={"comporto_windows": (), "carenza_by_event": _EVENTS}
    )

    assert not _reach(date(2026, 1, 1), rules=rules)
    assert _reach(date(2026, 1, 2), rules=rules)
    assert not _reach(date(2026, 1, 2), hired=date(2026, 1, 2), rules=rules)


@pytest.mark.parametrize(
    ("known", "asked"),
    [(date(2025, 8, 29), False), (date(2025, 8, 30), True), (date(2025, 3, 11), False)],
)
def test_a_vertical_part_time_asks_the_agreed_days(known: date, *, asked: bool) -> None:
    """Five days a week: 261 agreed days in the 365, more than 130 past it.

    Seven are of the illness (2 to 10 March); 11 March to 28 August hold 123
    weekdays, 130 with them, and the 29 August is one more.
    """
    band = _WINDOW.model_copy(update={"vertical_agreed_share": Decimal("0.5")})
    rules = _RULES.model_copy(update={"comporto_bands": (band,)})
    pattern = WorkPattern(months=frozenset(range(1, 13)))

    assert _reach(known, rules=rules, pattern=pattern) is asked
