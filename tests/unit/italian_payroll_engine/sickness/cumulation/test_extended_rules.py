"""Boundaries of prolonged, doubled and disability sickness counts."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.cumulation.doubling.models import (
    ShortAbsenceDoubling,
)
from italian_payroll_engine.sickness.cumulation.extended import rules
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )

_DAY = date(2026, 3, 5)


def test_short_days_are_doubled_in_the_clipped_window_and_unit() -> None:
    """The first event counts once, the second twice and its Sunday not at all."""
    doubling = ShortAbsenceDoubling(
        max_days=3,
        exempt_events=1,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )
    cumulation = cast("SicknessCumulation", SimpleNamespace(short_doubled=doubling))
    thu, fri = date(2026, 2, 26), date(2026, 2, 27)
    sun, mon = date(2026, 3, 1), date(2026, 3, 2)
    episodes = (SicknessEpisode("first", thu, fri), SicknessEpisode("second", sun, mon))
    measured = {(fri, fri): 1, (sun, mon): 1}
    assert (
        rules.sick_days(cumulation, episodes, fri, mon, lambda a, b: measured[a, b])
        == 3
    )


@pytest.mark.parametrize("count", [5, 8])
def test_disability_extension_uses_the_first_day_over_the_limit(count: int) -> None:
    """Monday first passes Sunday's count of five, despite a later plateau."""
    first_over = date(2026, 3, 2)
    dated_count = {1: 5, 2: 6, 3: 7, 4: 7, 5: count}
    extra = Mock(return_value=4)
    cumulation = SimpleNamespace(disability=SimpleNamespace(extra_days=extra))
    treatment = cast(
        "CumulativeTreatment",
        SimpleNamespace(
            cumulation=cumulation,
            worker=SicknessWorker(),
            comporto_count=lambda day: dated_count.get(day.day, 5),
            comporto_limit=lambda: 5,
        ),
    )
    assert rules._extension(treatment, _DAY) is (count == 8)
    if count == 5:
        extra.assert_not_called()
    else:
        extra.assert_called_once_with(0, first_over)


def test_a_day_counted_twice_passes_the_limit_on_its_own_date() -> None:
    """5 March moves the count from five to seven: 4 March was within five."""
    extra = Mock(return_value=2)
    treatment = cast(
        "CumulativeTreatment",
        SimpleNamespace(
            cumulation=SimpleNamespace(disability=SimpleNamespace(extra_days=extra)),
            worker=SicknessWorker(),
            comporto_count=lambda day: 7 if day == _DAY else 5,
            comporto_limit=lambda: 5,
        ),
    )
    assert rules._extension(treatment, _DAY)
    extra.assert_called_once_with(0, _DAY)


@pytest.mark.parametrize(
    ("start", "limit", "qualified"),
    [
        (date(2026, 3, 1), 10, True),
        (date(2026, 3, 1), 11, False),
        (date(2026, 3, 2), 8, False),
    ],
)
def test_long_event_counts_one_preceding_spell_only_within_the_gap(
    start: date, limit: int, qualified: bool
) -> None:
    """Five prior days ending Jan 31 may count again through Mar 1, not Mar 2."""
    earlier = SicknessEpisode("prior", date(2026, 1, 27), date(2026, 1, 31))
    current = SicknessEpisode("current", start, _DAY)
    treatment = cast(
        "CumulativeTreatment",
        SimpleNamespace(
            earlier=(earlier,),
            episode=current,
            cumulation=SimpleNamespace(continuous_extension_gap_months=1),
        ),
    )
    assert rules._long_event(treatment, _DAY, limit) is qualified


@pytest.mark.parametrize(
    ("count", "limit", "expected"), [(5, 10, 3), (6, 10, 8), (6, None, 3)]
)
def test_prolonged_full_pay_only_applies_after_the_ordinary_limit(
    count: int, limit: int | None, expected: int
) -> None:
    """Five counted days keep three at full pay; the sixth expands that to eight."""
    full = Mock(return_value=8)
    treatment = cast(
        "CumulativeTreatment",
        SimpleNamespace(
            band=SimpleNamespace(full_pay_days=3, comporto_days=5),
            cumulation=SimpleNamespace(prolonged=SimpleNamespace(full_pay_of=full)),
            prolonged_limit=lambda: limit,
            episode=SicknessEpisode("sample", _DAY, _DAY),
            comporto_count=lambda _: count,
            worker=SicknessWorker(),
        ),
    )
    assert rules.full_pay_days(treatment) == expected
    if expected == 3:
        full.assert_not_called()
    else:
        full.assert_called_once_with(0)


@pytest.mark.parametrize("certified", [True, False])
def test_certified_extra_days_are_not_given_on_an_unstated_diagnosis(
    certified: bool,
) -> None:
    """Five extra days are available only with a qualifying diagnosis."""
    episode = SicknessEpisode(
        "sample",
        _DAY,
        _DAY,
        serious_illness_kind=SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
        if certified
        else None,
    )
    treatment = cast(
        "CumulativeTreatment",
        SimpleNamespace(
            cumulation=SimpleNamespace(
                continuous_extension_days=0,
                continuous_extension_event_days=None,
                certified_extension_days=5,
                hospital_relapse=None,
            ),
            worker=SicknessWorker(),
            episode=episode,
        ),
    )
    assert rules.continuous_extension(treatment, _DAY, 5) == (5 if certified else 0)


def _running(
    *,
    start: date = date(2026, 3, 1),
    counted: int = 5,
    serious: bool = False,
    fixed_term: bool = False,
) -> CumulativeTreatment:
    """Build an illness to 10 March, after two days of February that touch it.

    Returns:
        A treatment whose comporto of 5 days extends by 3 for over ten days.
    """
    earlier = (
        SicknessEpisode("old", date(2026, 1, 5), date(2026, 1, 9)),
        SicknessEpisode("touching", date(2026, 2, 27), date(2026, 2, 28)),
    )
    current = SicknessEpisode("current", start, date(2026, 3, 10))
    counts = {date(2026, 2, 27): counted, start: counted}
    return cast(
        "CumulativeTreatment",
        SimpleNamespace(
            earlier=earlier,
            episode=current,
            worker=SimpleNamespace(fixed_term=fixed_term),
            cumulation=SimpleNamespace(
                hospital_relapse=None,
                continuous_extension_days=3,
                continuous_extension_event_days=10,
            ),
            special_eligible=lambda: serious,
            comporto_count=counts.__getitem__,
        ),
    )


@pytest.mark.parametrize(
    ("treatment", "extra"),
    [
        (_running(), 3),
        (_running(start=date(2026, 3, 2)), 0),
        (_running(counted=6), 0),
        (_running(serious=True), 0),
        (_running(fixed_term=True), 3),
    ],
    ids=["twelve-days", "nine-days", "begun-after", "serious", "fixed-term"],
)
def test_the_illness_running_at_the_end_extends_the_comporto(
    treatment: CumulativeTreatment, extra: int
) -> None:
    """Mobilità art. 31.6: over the days, begun within the comporto of five.

    27 February to 10 March is one event of twelve days; from 2 March it is nine.
    """
    assert rules.continuous_extension(treatment, _DAY, 5) == extra


@pytest.mark.parametrize(("last", "extra"), [(10, 0), (11, 3)])
def test_the_length_of_the_running_illness_passes_the_days(
    last: int, extra: int
) -> None:
    """Ten days are not "superiore a" ten; eleven are."""
    treatment = _running()
    alone = SimpleNamespace(**{
        **vars(treatment),
        "earlier": (),
        "episode": SicknessEpisode("one", date(2026, 3, 1), date(2026, 3, last)),
    })

    found = rules.continuous_extension(cast("CumulativeTreatment", alone), _DAY, 5)
    assert found == extra
