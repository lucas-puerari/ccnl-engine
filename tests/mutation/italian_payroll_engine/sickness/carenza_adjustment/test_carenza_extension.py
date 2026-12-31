"""Certificate length, idempotency and the threshold for waiting pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.carenza_adjustment.rules import carenza_adjustment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(
    month: int,
    end: date,
    opening: PeriodState,
    *,
    start: int = 28,
    three_days: bool = False,
) -> PeriodResult:
    week = WeeklyHours(Decimal(24 if three_days else 40))
    days = (Decimal(8),) * 3 + (Decimal(0),) * 4
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=month),
        payment_date=date(2026, month, 27),
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code="3",
        seniority=new_hire(),
        opening_state=opening,
        events=(sickness_episode("same", date(2026, 1, start), end),),
        category=WorkerCategory.OPERAIO,
        weekly_hours=week,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=WorkPattern(days) if three_days else None,
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


@pytest.mark.parametrize(
    ("length", "expected"),
    [(7, Decimal(0)), (8, Decimal(0)), (9, Decimal("204.21"))],
)
def test_minimum_length_in_one_month(length: int, expected: Decimal) -> None:
    """From 12 January, only day 9 passes the eight-day minimum: EUR 204.21."""
    result = _run(1, date(2026, 1, 11 + length), PeriodState.zero(), start=12)
    amount = sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_crnz")),
        Decimal(0),
    )
    assert amount == expected


def test_cut_remembers_largest_certificate_end() -> None:
    """A certificate to 6 February survives the cut at 31 January."""
    episode = SicknessEpisode("same", date(2026, 1, 28), date(2026, 2, 6))
    cut = episode.through(date(2026, 1, 31))
    assert cut.ended_on == date(2026, 1, 31)
    assert cut.certified_until == date(2026, 2, 6)
    assert cut.through(date(2026, 1, 30)).certified_until == date(2026, 2, 6)


@pytest.mark.parametrize("value", ["2026-02-06", date(2026, 1, 30)])
def test_invalid_certificate_end(value: object) -> None:
    """Reject non-date values and ends before the recorded episode."""
    with pytest.raises(InvalidInputError, match="certified_until"):
        SicknessEpisode(
            "same",
            date(2026, 1, 28),
            date(2026, 1, 31),
            certified_until=value,  # type: ignore[arg-type]
        )


def test_short_extension_then_long_extension_settles_only_once() -> None:
    """Four days, then eight: EUR 0; a March certificate pays EUR 204.21."""
    january = _run(1, date(2026, 1, 31), PeriodState.zero())
    february = _run(2, date(2026, 2, 4), january.closing_state)
    assert not any("_crnz_extension" in item.item_id for item in february.pay_items)
    march = _run(3, date(2026, 3, 2), february.closing_state)
    adjustment = [item for item in march.pay_items if "_crnz_extension" in item.item_id]
    assert len(adjustment) == 1
    assert adjustment[0].amount == Decimal("204.21")
    assert march.closing_state.accrual.sickness_episodes[0].certified_until == date(
        2026, 3, 2
    )


def test_state_with_known_certificate_does_not_adjust_again() -> None:
    """January already knew 6 February: no retroactive posting in February."""
    january = _run(1, date(2026, 2, 6), PeriodState.zero())
    assert january.closing_state.accrual.sickness_episodes[0].certified_until == date(
        2026, 2, 6
    )
    february = _run(2, date(2026, 2, 6), january.closing_state)
    assert not any("_crnz_extension" in item.item_id for item in february.pay_items)


def test_without_the_terms_of_a_paid_run_nothing_is_adjusted() -> None:
    """No employment span, rules, quota or pay chain: no adjustment."""
    episode = SicknessEpisode("same", date(2026, 1, 28), date(2026, 3, 2))

    assert carenza_adjustment(episode, SicknessTerms()) is None


def test_a_day_off_not_taken_off_is_not_given_back() -> None:
    """Three days a week from Wednesday 28 January: one day comes back, not three.

    1,472.00 x 24 / 40 / 173 x 8 is 40.84; Thursday and Friday were days off, so
    January took nothing off for them: Wednesday is 40.84, and the three days
    122.52.  The Saturday is no day of a week of five.
    """
    january = _run(1, date(2026, 1, 31), PeriodState.zero(), three_days=True)
    march = _run(3, date(2026, 3, 2), january.closing_state, three_days=True)
    (item,) = [i for i in march.pay_items if "_crnz_extension" in i.item_id]
    assert item.amount == Decimal("40.84")
    assert item.quantity == Decimal(1)
    (decision,) = [
        d for d in march.decisions if d.reason_code == "sickness_carenza_extension"
    ]
    taken = {k: v for k, v in decision.inputs.items() if k.endswith("_deduction")}
    assert taken == {
        "previous_deduction": Decimal("40.84"),
        "current_deduction": Decimal("122.52"),
    }
