"""Mutation-resistant boundaries of proportionally paid sickness tiers."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.contract.paid.models import (
    PaidPeriodProportion,
)


def _rule() -> PaidPeriodProportion:
    """Return the thirty to 180 day paid-period rule.

    Returns:
        The rule for a 540-day reference scale.
    """
    return PaidPeriodProportion(
        reference_days=540,
        minimum_days=30,
        maximum_days=180,
        full_under_months=2,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
    )


def _band() -> SicknessSeniorityBand:
    """Return the ordinary full, ninety and half-pay band.

    Returns:
        The band's 270/90/180 days of pay and 540 days of comporto.
    """
    return SicknessSeniorityBand(
        seniority_months_from=0,
        full_pay_days=270,
        comporto_days=540,
        steps=(
            SicknessDayBand(
                day_from=271, day_until=361, integration_rate=Decimal(".9")
            ),
            SicknessDayBand(
                day_from=361, day_until=541, integration_rate=Decimal(".5")
            ),
        ),
    )


@pytest.mark.parametrize(
    ("prior", "paid"),
    [(None, 30), (0, 30), (29, 30), (30, 30), (90, 90), (180, 180), (181, 180)],
)
def test_paid_days_clamp(prior: int | None, paid: int) -> None:
    """The minimum is 30, the maximum 180, otherwise use days worked."""
    assert _rule().paid_days(prior) == paid


@pytest.mark.parametrize(
    ("prior", "full", "first_step", "half_step", "last"),
    [
        (30, 15, 16, 21, 31),
        (90, 45, 46, 61, 91),
        (180, 90, 91, 121, 181),
    ],
)
def test_proportional_boundaries(
    prior: int, full: int, first_step: int, half_step: int, last: int
) -> None:
    """Divide 270, 360 and 540 by 540 then multiply by paid days."""
    result = _rule().band(_band(), prior, date(2026, 1, 1), date(2026, 4, 1))
    assert result.full_pay_days == full
    assert result.steps[0].day_from == first_step
    assert result.steps[1].day_from == result.steps[0].day_until == half_step
    assert result.steps[1].day_until == last
    assert result.comporto_days == 540


def test_short_absence_only_full_pay() -> None:
    """From February 1 to March 31 is less than two calendar months."""
    result = _rule().band(_band(), 90, date(2026, 2, 1), date(2026, 3, 31))
    assert result.full_pay_days == 90
    assert result.steps == ()
    assert result.comporto_days == 540


def test_exactly_two_months_retains_reduced_tiers() -> None:
    """An illness ending April 1 reaches two months, not the exception."""
    result = _rule().band(_band(), 90, date(2026, 2, 1), date(2026, 4, 1))
    assert result.full_pay_days == 45
    assert result.steps[0].integration_rate == Decimal(".9")


@pytest.mark.parametrize(
    ("contract", "payable", "full", "steps"),
    [
        (90, 90, 45, ((46, 61), (61, 91))),
        (90, 70, 45, ((46, 61), (61, 71))),
        (180, 90, 90, ()),
        (90, 59, 59, ()),
        (45, 90, 45, ()),
        (600, 180, 180, ()),
        (None, 90, 90, ()),
    ],
)
def test_contract_length_scales_tiers_not_job_protection(
    contract: int | None, payable: int, full: int, steps: tuple[tuple[int, int], ...]
) -> None:
    """Use the agreed length for shares and paid days only for the ceiling."""
    rule = _rule().model_copy(update={"scale_by_contract": True})
    result = rule.band(
        _band(), payable, date(2026, 2, 1), date(2026, 5, 1), contract_days=contract
    )
    assert result.full_pay_days == full
    assert tuple((step.day_from, step.day_until) for step in result.steps) == steps
    assert result.comporto_days == 540


@pytest.mark.parametrize(("paid", "full"), [(30, 30), (100, 59), (180, 90)])
def test_calendar_full_pay_floor_respects_ceiling_and_higher_tier(
    paid: int, full: int
) -> None:
    """The first 59 days are full unless pay ends sooner or already lasts longer."""
    rule = _rule().model_copy(update={"initial_full_pay_floor": True})
    result = rule.band(_band(), paid, date(2026, 1, 11), date(2026, 4, 1))
    assert result.full_pay_days == full
    assert result.steps[-1].day_until == paid + 1
    assert result.comporto_days == 540


@pytest.mark.parametrize(
    ("enabled", "effective", "full"),
    [(True, None, 61), (True, 7, 61), (True, 8, 45), (False, 7, 45)],
)
def test_dated_full_pay_floor(enabled: bool, effective: int | None, full: int) -> None:
    """The dated floor begins inclusively and does not change the rest of the band."""
    rule = _rule().model_copy(
        update={
            "initial_full_pay_floor": enabled,
            "full_pay_floor_from": None
            if effective is None
            else date(2026, 8, effective),
        }
    )
    ordinary = _band()
    expected = ordinary.model_copy(
        update={
            "full_pay_days": full,
            "steps": (
                SicknessDayBand(
                    day_from=46, day_until=61, integration_rate=Decimal(".9")
                ),
                SicknessDayBand(
                    day_from=61, day_until=91, integration_rate=Decimal(".5")
                ),
            ),
        }
    )
    assert rule.band(ordinary, 90, date(2026, 8, 7), date(2026, 11, 1)) == expected


def test_contract_length_caps_an_open_reduced_tier() -> None:
    """An open tier must stop when the payable days end."""
    rule = _rule().model_copy(update={"scale_by_contract": True})
    ordinary = _band()
    open_step = ordinary.steps[0].model_copy(update={"day_until": None})
    result = rule.band(
        ordinary.model_copy(update={"steps": (open_step,)}),
        70,
        date(2026, 2, 1),
        date(2026, 5, 1),
        contract_days=90,
    )
    assert result.steps[0].day_from == 46
    assert result.steps[0].day_until == 71
