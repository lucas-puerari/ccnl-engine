"""The steps of a serious illness in a sickness band."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
)

_HALF = SicknessDayBand(day_from=181, day_until=361, integration_rate=Decimal("0.5"))
_SERIOUS = SicknessDayBand(day_from=241, day_until=421, integration_rate=Decimal("0.4"))


def _band(**extra: object) -> SicknessSeniorityBand:
    return SicknessSeniorityBand.model_validate({
        "seniority_months_from": 0,
        "full_pay_days": 180,
        "comporto_days": 420,
        "steps": (_HALF,),
        **extra,
    })


def test_a_serious_illness_takes_the_serious_steps() -> None:
    """Day 400: the serious step, nothing on the ordinary ones."""
    band = _band(serious_full_pay_days=240, serious_steps=(_SERIOUS,))
    assert band.step_rate(400, serious=True) == Decimal("0.4")
    assert band.step_rate(400) is None
    assert band.step_rate(200) == Decimal("0.5")


def test_without_serious_steps_the_ordinary_ones_hold() -> None:
    """A serious illness on a band with no serious steps."""
    assert _band(serious_full_pay_days=240).step_rate(200, serious=True) == Decimal(
        "0.5"
    )


@pytest.mark.parametrize(
    "extra",
    [
        {"serious_steps": (_SERIOUS,)},
        {"serious_full_pay_days": 241, "serious_steps": (_SERIOUS,)},
    ],
    ids=["no-serious-full-pay", "step-inside-full-pay"],
)
def test_the_serious_steps_follow_the_serious_full_pay(
    extra: dict[str, object],
) -> None:
    """The serious steps start after the serious full-pay days."""
    with pytest.raises(ValidationError, match="serious_steps"):
        _band(**extra)


def test_calendar_conversion_moves_only_month_boundaries() -> None:
    """Six months from February have 181 days, versus 180 conventionally."""
    band = _band(
        full_pay_months=6,
        treatment_months=12,
        window_months=24,
        steps=(
            SicknessDayBand(
                day_from=181, day_until=220, integration_rate=Decimal(".5")
            ),
            SicknessDayBand(
                day_from=220, day_until=361, integration_rate=Decimal(".4")
            ),
        ),
    )
    dated = band.by_calendar(date(2026, 2, 1))
    assert (dated.full_pay_days, dated.comporto_days) == (181, 420)
    assert [(step.day_from, step.day_until) for step in dated.steps] == [
        (182, 220),
        (220, 366),
    ]
