"""RSA AIOP, CCNL of 10 December 2026: the rules in force from 11 December.

Level C, 1,419.80 a month by 26: 54.61 a day.  An episode of nine working
days, three of carenza and six more, no INPS share without a category.
November (2012 art. 39 a: "il 100% della retribuzione globale netta"):
3 x 54.6077 = 163.82 and 6 x 54.6077 = 327.65.  December (art. 43, p. 30:
90% for days 1-17): 147.44 and 294.89.  Holiday work: 8 November hours
at 15% of 1,419.80 / 173, 9.85; from 11 December 17.82 a turn beyond half
its hours, 8.91 up to half (art. 60, p. 39).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req, _sick


def _aiop(month: int, *events: object) -> dict[str, Decimal]:
    result = calculate_period(
        _req(month, *events, slug="rsa-aiop", level="C", category=None),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return _sick(result)


@pytest.mark.census("rsa-aiop")
@pytest.mark.parametrize(
    ("month", "first", "last", "carenza", "integration"),
    [
        (11, date(2026, 11, 2), date(2026, 11, 11), "163.82", "327.65"),
        (12, date(2026, 12, 14), date(2026, 12, 23), "147.44", "294.89"),
    ],
)
def test_the_sickness_rules_of_the_month(
    month: int, first: date, last: date, carenza: str, integration: str
) -> None:
    """The 2012 rules to November, those of art. 43 in December."""
    paid = _aiop(month, sickness_episode("c", first, last))

    assert paid["crnz"] == Decimal(carenza)
    assert paid["intg"] == Decimal(integration)


@pytest.mark.census("rsa-aiop")
@pytest.mark.parametrize(
    ("month", "event", "amount"),
    [
        (11, HolidayWorkEvent(date(2026, 11, 1), hours=Decimal(8)), "9.85"),
        (
            12,
            HolidayWorkEvent(date(2026, 12, 25), shifts=1, service="over_half_shift"),
            "17.82",
        ),
        (
            12,
            HolidayWorkEvent(date(2026, 12, 26), shifts=1, service="half_shift"),
            "8.91",
        ),
    ],
)
def test_the_holiday_allowance(
    month: int, event: HolidayWorkEvent, amount: str
) -> None:
    """15% an hour before the effects, a fixed amount a turn after."""
    assert _aiop(month, event) == {"evt0": Decimal(amount)}
