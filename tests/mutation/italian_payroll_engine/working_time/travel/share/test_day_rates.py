"""The share of the daily pay that steps down with the days of the mission.

Tessile moda artigianato art. 85, vetro impiegati (stesura 16 July 2024, PDF
p. 113, sha256 a42631366ff40865c48517ad61ee7b93002a1a938945946741cff3161d30f310):
40% "se la missione dura oltre le 12 ore e fino a 6 giorni", "al 25% della
retribuzione per i periodi di missione da 7 a 30 giorni", "al 20% [...] nel
caso di missione di durata e con decorrenza dall'inizio del secondo mese, o
nei casi in cui la frequenza dei viaggi costituisca caratteristica propria
delle mansioni".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.quotas import share_amount
from italian_payroll_engine.working_time.travel.share.models import (
    MissionDayRate,
    TravelDailyShare,
)
from italian_payroll_engine.working_time.travel.share.rules import day_rate

_VETRO = TravelDailyShare(
    rate=Decimal("0.40"),
    base="minimum",
    divisor=Decimal(25),
    habitual_rate=Decimal("0.20"),
    day_rates=(
        MissionDayRate(from_day=7, rate=Decimal("0.25")),
        MissionDayRate(from_day=31, rate=Decimal("0.20")),
    ),
)


def _event(
    day: int | None, days: int = 1, *, habitual: bool = False
) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=days,
        outside_municipality=True,
        meals_lodging="none",
        mission_day=day,
        habitual_travel=habitual,
    )


@pytest.mark.parametrize(
    ("day", "days", "rate"),
    [
        (1, 6, "0.40"),
        (6, 1, "0.40"),
        (7, 1, "0.25"),
        (7, 24, "0.25"),
        (30, 1, "0.25"),
        (31, 1, "0.20"),
        (45, 10, "0.20"),
    ],
)
def test_the_share_of_the_day_of_the_mission(day: int, days: int, rate: str) -> None:
    """Days 1-6 at 40%, 7-30 at 25%, from 31 at 20%."""
    assert day_rate(_event(day, days), _VETRO) == Decimal(rate)


@pytest.mark.parametrize(("day", "days"), [(5, 3), (6, 2), (30, 2), (2, 30)])
def test_a_block_across_a_change_is_rejected(day: int, days: int) -> None:
    """The block must be split on day 7 and on day 31."""
    with pytest.raises(InvalidInputError, match="split the event"):
        day_rate(_event(day, days), _VETRO)


def test_the_day_of_the_mission_is_required() -> None:
    """Without it the share of the block is unknown."""
    with pytest.raises(MissingRuleError, match="the block starts on"):
        day_rate(_event(None), _VETRO)


def test_a_share_without_day_rates_reads_no_day() -> None:
    """Every other CCNL pays one share of every day."""
    plain = _VETRO.model_copy(update={"day_rates": ()})

    assert day_rate(_event(None), plain) is None


@pytest.mark.parametrize(
    ("day", "habitual", "amount"),
    [
        (1, False, "32.00"),
        (7, False, "20.00"),
        (31, False, "16.00"),
        (7, True, "16.00"),
    ],
)
def test_the_diaria_of_the_day(day: int, habitual: bool, amount: str) -> None:
    """2,000 a month over 25 is 80 a day: 40%, 25%, 20%; habitual travel 20%."""
    event = _event(day, habitual=habitual)

    assert share_amount(event, _VETRO, Decimal(2000)) == Decimal(amount)


def test_the_day_rates_start_on_growing_days() -> None:
    """Two rates on the same day, or out of order, are rejected."""
    late, early = (
        MissionDayRate(from_day=31, rate=Decimal("0.20")),
        MissionDayRate(from_day=7, rate=Decimal("0.25")),
    )
    for rates in ((late, early), (early, early)):
        with pytest.raises(ValidationError, match="growing days"):
            TravelDailyShare(rate=Decimal("0.40"), base="minimum", day_rates=rates)


def test_a_day_rate_starts_after_the_first_day() -> None:
    """The first day takes ``rate``."""
    with pytest.raises(ValidationError):
        MissionDayRate(from_day=1, rate=Decimal("0.25"))
