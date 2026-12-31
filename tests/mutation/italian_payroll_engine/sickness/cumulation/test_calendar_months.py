"""Bands that hold in calendar months for a single illness.

Commercio protocol 1 art. 12: 5 months of full and 3 of half pay within 12
months, "anche in caso di diverse malattie".  From 1 February 2026 five months
are 150 days and eight 242; in days, for several illnesses, 152 and 243.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.results import cumulation_report
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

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


#: Logistica art. 63 A cc. 7 and 12: 3 months in full and 5 at half, the job
#: kept 245 days: three months from 1 February 2026 are 89 days, eight 242.
_KEPT_IN_DAYS = {
    "seniority_months_from": 0,
    "full_pay_days": 90,
    "full_pay_months": 3,
    "comporto_days": 245,
    "treatment_months": 8,
    "window_months": 24,
    "steps": (SicknessDayBand(day_from=91, day_until=241, integration_rate=_HALF),),
}


def test_the_treatment_ends_in_months_and_the_job_is_kept_in_days() -> None:
    """Days 1-89 in full, 90-242 at half, 245 of comporto; as printed for several."""
    cumulation = _CUMULATION.model_copy(
        update={"bands": (SicknessSeniorityBand.model_validate(_KEPT_IN_DAYS),)}
    )
    one, several = (
        replace(_treatment(*past), cumulation=cumulation).band
        for past in ((), (_past(date(2025, 12, 10)),))
    )

    assert (one.full_pay_days, one.comporto_days) == (89, 245)
    assert [(s.day_from, s.day_until) for s in one.steps] == [(90, 243)]
    assert (several.full_pay_days, several.comporto_days) == (90, 245)
    assert [(s.day_from, s.day_until) for s in several.steps] == [(91, 241)]


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"full_pay_months": None}, "full_pay_months goes with"),
        ({"treatment_months": None}, "full_pay_months goes with"),
        ({"window_months": None}, "and window_months"),
        ({"steps": ()}, "treatment_months is the end of the last of the steps"),
        (
            {"steps": (SicknessDayBand(day_from=91, integration_rate=_HALF),)},
            "treatment_months is the end of the last of the steps",
        ),
    ],
)
def test_the_months_of_the_treatment_are_checked(
    changes: dict[str, object], message: str
) -> None:
    """They need the full pay in months, the window and a last step that ends."""
    with pytest.raises(ValidationError, match=message):
        SicknessSeniorityBand.model_validate({**_KEPT_IN_DAYS, **changes})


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


def _therapy(stated: int, last: date) -> SicknessEpisode:
    """Build an illness of four days, the first ``stated`` of them left out.

    Returns:
        The earlier illness, which ends on ``last``.
    """
    first = last - timedelta(days=3)
    out = tuple(first + timedelta(days=n) for n in range(stated))
    return SicknessEpisode("past", first, last, excluded_comporto_days=out)


@pytest.mark.parametrize(
    ("stated", "last", "excluded", "full"),
    [
        (4, date(2025, 12, 10), True, 150),
        (3, date(2025, 12, 10), True, 152),
        (4, date(2025, 12, 10), False, 152),
        (3, date(2025, 2, 3), True, 152),
        (4, date(2025, 2, 3), True, 150),
    ],
    ids=["all-out", "one-counted", "no-clause", "window-one-counted", "window-out"],
)
def test_an_illness_out_of_the_counts_keeps_the_months(
    stated: int, last: date, excluded: bool, full: int
) -> None:
    """Autoscuole art. 23 A c. 8: tuberculosis is not added to the illnesses.

    The window opens on 2 February 2025: an illness to the 3rd has two days in it.
    """
    treatment = _treatment(_therapy(stated, last))
    rules = load_ccnl("autoscuole-unasca").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.cumulation is not None
    clause = rules.sickness_rules.cumulation.excluded_from_counts
    cumulation = _CUMULATION.model_copy(
        update={"excluded_from_counts": clause if excluded else None}
    )

    assert replace(treatment, cumulation=cumulation).band.full_pay_days == full


@pytest.mark.parametrize(("excluded", "full"), [(True, 150), (False, 152)])
def test_a_hospital_stay_out_of_the_counts_keeps_the_months(
    excluded: bool, full: int
) -> None:
    """An illness spent whole in hospital, for a CCNL that leaves the stays out."""
    first, last = date(2025, 12, 1), date(2025, 12, 10)
    past = SicknessEpisode("past", first, last, hospital_stays=((first, last),))
    cumulation = _CUMULATION.model_copy(
        update={"hospital_excluded_from_counts": excluded}
    )

    band = replace(_treatment(past), cumulation=cumulation).band
    assert band.full_pay_days == full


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
    with pytest.raises(
        ValidationError, match="full_pay_months goes with comporto_months or"
    ):
        SicknessSeniorityBand.model_validate({
            "seniority_months_from": 0,
            "full_pay_days": 152,
            "comporto_days": 243,
            **stated,
        })
