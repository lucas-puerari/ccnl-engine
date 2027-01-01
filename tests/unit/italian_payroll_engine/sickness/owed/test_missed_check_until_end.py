"""Boundary cases for losing employer sick pay after a missed check."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.owed.models import OwedSickPay
from italian_payroll_engine.sickness.owed.rules import kept_share


@pytest.mark.parametrize(
    ("day", "kept"),
    [
        (date(2026, 1, 4), Decimal(1)),
        (date(2026, 1, 5), Decimal(0)),
        (date(2026, 1, 6), Decimal(0)),
    ],
)
def test_the_day_of_the_missed_check_is_the_first_lost_day(
    day: date, kept: Decimal
) -> None:
    """The missed fifth, not the fourth, starts the loss to the end."""
    episode = SicknessEpisode(
        "ill",
        date(2026, 1, 1),
        date(2026, 1, 8),
        missed_check_on=date(2026, 1, 5),
    )
    assert kept_share(episode, OwedSickPay(missed_check_until_end=True), 5, day) == kept


def test_a_hospital_stay_keeps_the_day_despite_a_missed_check() -> None:
    """A documented hospital day does not lose its employer pay."""
    episode = SicknessEpisode(
        "ill",
        date(2026, 1, 1),
        date(2026, 1, 8),
        missed_check_on=date(2026, 1, 5),
        hospital_stays=((date(2026, 1, 6), date(2026, 1, 6)),),
    )
    assert kept_share(
        episode, OwedSickPay(missed_check_until_end=True), 6, date(2026, 1, 6)
    ) == Decimal(1)
