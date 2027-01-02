"""Direct employer pay for hourly building workers under Edilizia ANCE art. 26."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.hourly.rules import hourly_segment_pay
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.types import present

_RULES = present(present(load_ccnl("edilizia-ance").work_rules).sickness_rules)
_SPEC = present(_RULES.hourly_employer_integration)
_CHAIN = MonthlyPayChain(Decimal(1730), Decimal(0), ())
_DIVISOR = Decimal(173)
_ZERO = Decimal(0)


@pytest.mark.parametrize(
    ("last_day", "waiting_pay"),
    [(date(2026, 3, 7), Decimal(0)), (date(2026, 3, 8), Decimal("36.63"))],
    ids=["six-days", "seven-days"],
)
def test_waiting_pay_starts_when_inclusive_episode_length_exceeds_six_days(
    last_day: date, waiting_pay: Decimal
) -> None:
    """The seventh day unlocks €10/hour x 40/6 hours x 0.5495 per waiting day."""
    first_day = date(2026, 3, 2)
    segment = SickDaySegment(first_day, first_day, 1, SickDayKind.CARENZA, _ZERO, _ZERO)

    actual = hourly_segment_pay(
        (_ZERO, _ZERO, _ZERO),
        _SPEC,
        segment,
        SicknessEpisode("ill", first_day, last_day),
        SicknessTerms(paid_by_the_hour=True),
        _CHAIN,
        _DIVISOR,
        excluded=False,
    )

    assert actual == (_ZERO, _ZERO, waiting_pay)


def test_previous_unjustified_absence_reduces_direct_employer_pay() -> None:
    """€10/hour x 40/6 hours x 0.3795 x (1 - 17.3/173) gives €22.77."""
    first_day, fourth_day = date(2026, 3, 2), date(2026, 3, 5)
    episode = SicknessEpisode(
        "ill", first_day, fourth_day, unjustified_absence_hours_before=Decimal("17.3")
    )
    half = Decimal("0.5")
    segment = SickDaySegment(
        fourth_day, fourth_day, 4, SickDayKind.INDEMNIFIED, half, half
    )

    actual = hourly_segment_pay(
        (Decimal(12), _ZERO, _ZERO),
        _SPEC,
        segment,
        episode,
        SicknessTerms(paid_by_the_hour=True),
        _CHAIN,
        _DIVISOR,
        excluded=False,
    )

    assert actual == (Decimal(12), Decimal("22.77"), _ZERO)


def test_national_holiday_does_not_earn_the_hourly_coefficient() -> None:
    """May 1 pays zero; Saturday pays €10/hour x 40/6 hours x 0.3795 = €25.30."""
    holiday, saturday = date(2026, 5, 1), date(2026, 5, 2)
    half = Decimal("0.5")
    segment = SickDaySegment(holiday, saturday, 5, SickDayKind.INDEMNIFIED, half, half)

    actual = hourly_segment_pay(
        (Decimal(12), _ZERO, _ZERO),
        _SPEC,
        segment,
        SicknessEpisode("ill", date(2026, 4, 27), saturday),
        SicknessTerms(paid_by_the_hour=True, holidays=load_national_holidays()),
        _CHAIN,
        _DIVISOR,
        excluded=False,
    )

    assert actual == (Decimal(12), Decimal("25.30"), _ZERO)
