"""Supplement rates of the employer's agreement, stated once.

Università ARAN art. 26 c. 6 leaves the night supplement to the integrative
agreement: an employer that states 3.00 an hour has 8 night hours priced at
24.00 without the event stating the amount.  A rate of the employer for a
work the CCNL prices replaces the CCNL band (Commercio night at 30%).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.second_level.inputs import SecondLevelAgreement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.facade import NightShiftEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.supplement.employer.inputs import (
    RateUnit,
    SecondLevelRate,
)
from italian_payroll_engine.working_time.supplement.models import SupplementWork

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_DAY = date(2026, 3, 11)


def _rate(**changes: object) -> SecondLevelRate:
    fields: dict[str, object] = {
        "work": SupplementWork.NIGHT,
        "rate": Decimal(3),
        "unit": RateUnit.PER_HOUR,
        "agreement": SecondLevelAgreement.COMPANY,
        "valid_from": date(2026, 1, 1),
        **changes,
    }
    return SecondLevelRate(**fields)  # type: ignore[arg-type]


def _night(
    ccnl: str, level: str, *rates: SecondLevelRate, day: date = _DAY
) -> CalculationDecision:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), second_level_rates=rates),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl,
            level_code=level,
            opening_state=PeriodState.zero(),
            events=(NightShiftEvent(day, hours=Decimal(8)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "night_work" and d.reason_code == "ccnl_supplement_applied"
    )
    return decision


def test_the_employer_rate_prices_a_delegated_supplement() -> None:
    """8 night hours at the 3.00 of the agreement: 24.00."""
    decision = _night("universita-aran", "COLLABORATORE", _rate())
    assert decision.amount == Decimal("24.00")
    assert decision.inputs["band_code"] == "EMPLOYER_NIGHT"


def test_without_the_rate_the_delegated_supplement_is_not_priced() -> None:
    """No CCNL band and no employer rate: the event must state the amount."""
    with pytest.raises((MissingRuleError, InvalidInputError)):
        _night("universita-aran", "COLLABORATORE")


def test_the_employer_rate_replaces_the_ccnl_band() -> None:
    """A company 30% in place of the CCNL night band of Commercio."""
    ccnl = _night("commercio-confcommercio", "4")
    company = _night(
        "commercio-confcommercio",
        "4",
        _rate(rate=Decimal("0.30"), unit=RateUnit.PERCENTAGE),
    )
    assert company.inputs["band_code"] == "EMPLOYER_NIGHT"
    assert company.inputs["band_supplement"] == Decimal("0.30")
    assert ccnl.inputs["band_code"] != "EMPLOYER_NIGHT"
    assert company.amount != ccnl.amount


def test_a_rate_out_of_force_or_of_another_level_leaves_the_ccnl_band() -> None:
    """Expired, future or reserved to another level: the CCNL band stays."""
    for rate in (
        _rate(valid_until=date(2026, 2, 28)),
        _rate(valid_from=date(2026, 4, 1)),
        _rate(levels=("1",)),
    ):
        decision = _night("commercio-confcommercio", "4", rate)
        assert decision.inputs["band_code"] != "EMPLOYER_NIGHT"


@pytest.mark.parametrize(
    ("first", "last", "day", "employer"),
    [
        pytest.param("2026-01-01", "2026-03-11", 11, True, id="last-day"),
        pytest.param("2026-01-01", "2026-03-11", 12, False, id="day-after"),
        pytest.param("2026-03-11", None, 11, True, id="first-day"),
        pytest.param("2026-03-11", None, 10, False, id="day-before"),
        pytest.param("2026-03-11", "2026-03-11", 11, True, id="one-day"),
        pytest.param("2026-03-31", None, 31, True, id="last-of-the-month"),
    ],
)
def test_a_night_is_priced_with_the_rate_of_its_day(
    first: str, last: str | None, day: int, employer: bool
) -> None:
    """Inside the agreement 8 hours at 3.00 are 24.00; outside, the CCNL 15%."""
    rate = _rate(
        valid_from=date.fromisoformat(first),
        valid_until=None if last is None else date.fromisoformat(last),
    )
    night = date(2026, 3, day)
    decision = _night("commercio-confcommercio", "4", rate, day=night)

    if employer:
        assert decision.inputs["band_code"] == "EMPLOYER_NIGHT"
        assert decision.amount == Decimal("24.00")
    else:
        ccnl = _night("commercio-confcommercio", "4", day=night)
        assert decision.inputs == ccnl.inputs
        assert decision.amount == ccnl.amount


@pytest.mark.parametrize(
    ("day", "amount"), [(10, "24.00"), (11, "32.00"), (20, "32.00"), (21, "24.00")]
)
def test_a_later_rate_takes_the_place_of_an_open_one(day: int, amount: str) -> None:
    """3.00 an hour all year, 4.00 from 11 to 20 March, in any order."""
    rates = (
        _rate(
            rate=Decimal(4), valid_from=date(2026, 3, 11), valid_until=date(2026, 3, 20)
        ),
        _rate(),
    )
    for stated in (rates, rates[::-1]):
        decision = _night(
            "commercio-confcommercio", "4", *stated, day=date(2026, 3, day)
        )
        assert decision.amount == Decimal(amount)


def test_a_rate_that_names_the_level_wins_over_a_general_one() -> None:
    """Level 4 has 4.00 of its own, even if the general rate starts later."""
    own = _rate(rate=Decimal(4), levels=("4",))
    general = _rate(valid_from=date(2026, 2, 1))
    decision = _night("commercio-confcommercio", "4", own, general)

    assert decision.amount == Decimal("32.00")
