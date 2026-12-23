"""Bands that hold in calendar months for a single illness.

Commercio protocol 1 art. 12: 5 months of full and 3 of half pay within 12
months, "anche in caso di diverse malattie".  From 1 February 2026 five months
are 150 days and eight 242; in days, for several illnesses, 152 and 243.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource
from ccnl_engine.sickness.cumulation.results import cumulation_report
from ccnl_engine.sickness.cumulation.rules import CumulativeTreatment
from ccnl_engine.sickness.cumulation.worker import SicknessWorker
from ccnl_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
)
from ccnl_engine.sickness.integration.cumulation import SicknessCumulation
from ccnl_engine.sickness.integration.models import SicknessRules
from ccnl_engine.sickness.models import SicknessEpisode

_ONE, _HALF = Decimal(1), Decimal("0.5")
_START = date(2026, 2, 1)


def _band(months_from: int, full: tuple[int, int], keep: tuple[int, int]) -> object:
    return SicknessSeniorityBand(
        seniority_months_from=months_from,
        full_pay_days=full[0],
        full_pay_months=full[1],
        comporto_days=keep[0],
        comporto_months=keep[1],
        window_months=12,
        steps=(
            SicknessDayBand(
                day_from=full[0] + 1, day_until=keep[0] + 1, integration_rate=_HALF
            ),
        ),
    )


_CUMULATION = SicknessCumulation.model_validate({
    "window_years": 1,
    "reduced_integration_rate": Decimal(0),
    "bands": (_band(0, (152, 5), (243, 8)), _band(72, (243, 8), (365, 12))),
})
_RULES = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    cumulation=_CUMULATION,
)


def _treatment(
    *earlier: SicknessEpisode,
    relapse_of: str | None = None,
    hired: date | None = date(2022, 1, 1),
) -> CumulativeTreatment:
    seniority = (
        None
        if hired is None
        else SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    )
    episode = SicknessEpisode("now", _START, date(2027, 1, 31), relapse_of=relapse_of)
    worker = SicknessWorker(seniority=seniority)
    return CumulativeTreatment(_RULES, _CUMULATION, episode, earlier, worker)


def _past(day: date) -> SicknessEpisode:
    return SicknessEpisode("past", day, day)


@pytest.mark.parametrize(
    ("day", "relapse_of", "limits"),
    [
        (None, None, (150, 242)),
        (date(2025, 2, 1), None, (150, 242)),
        (date(2025, 2, 2), None, (152, 243)),
        (date(2025, 12, 10), "past", (151, 243)),
    ],
    ids=["alone", "before-the-window", "first-day-of-the-window", "relapse"],
)
def test_the_limits_of_the_band(
    day: date | None, relapse_of: str | None, limits: tuple[int, int]
) -> None:
    """The twelve months that end on 1 February 2026 open on 2 February 2025.

    A relapse counts from 10 December: to 10 May 151 days, to 10 August 243.
    """
    earlier = () if day is None else (_past(day),)
    band = _treatment(*earlier, relapse_of=relapse_of).band

    assert (band.full_pay_days, band.comporto_days) == limits
    (step,) = band.steps
    assert (step.day_from, step.day_until) == (limits[0] + 1, limits[1] + 1)
    assert step.integration_rate == _HALF


def test_the_days_of_one_illness() -> None:
    """Full pay to day 150, half to day 242, past the comporto on day 243."""
    treatment = _treatment()
    days = [
        treatment.day(n, _START + timedelta(days=n - 1)) for n in (150, 151, 242, 243)
    ]

    assert [d.rate for d in days[:3]] == [_ONE, _HALF, _HALF]
    assert [d.beyond_comporto for d in days] == [False, False, False, True]


@pytest.mark.parametrize(("last", "reach"), [(150, False), (151, True)])
def test_an_unknown_seniority_matters_past_the_months(last: int, reach: bool) -> None:
    """The first band ends its full pay on day 150; its band never changes."""
    span = (_START, _START + timedelta(days=last - 1))
    report = cumulation_report(_treatment(hired=None), span)

    assert report.seniority_reach is reach
    assert report.band_changes is False


def test_the_band_of_a_seniority_that_grows_within_the_illness() -> None:
    """Hired on 1 March 2020: 72 months on the 29th day of the illness."""
    treatment = _treatment(hired=date(2020, 3, 1))

    changes = [
        cumulation_report(treatment, (_START, date(2026, 2, last))).band_changes
        for last in (27, 28)
    ]
    after = cumulation_report(treatment, (_START, date(2026, 3, 1))).band_changes

    assert changes == [False, False]
    assert after is True


@pytest.mark.parametrize(
    "stated",
    [
        {"full_pay_months": 5, "window_months": 12},
        {"comporto_months": 8, "window_months": 12},
        {"full_pay_months": 5, "comporto_months": 8},
    ],
)
def test_the_months_go_together_with_a_window(stated: dict[str, int]) -> None:
    """One of the two months alone, or both without a window, are refused."""
    with pytest.raises(ValidationError, match="go together, with window_months"):
        SicknessSeniorityBand.model_validate({
            "seniority_months_from": 0,
            "full_pay_days": 152,
            "comporto_days": 243,
            **stated,
        })
