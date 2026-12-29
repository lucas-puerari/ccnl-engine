"""Confesercenti terziario arts. 89, 190, 191, 196 and 197: sickness (2026 text).

Signed text of 27 February 2026, pp. 136-139: INPS pays 50% of the daily pay
on days 4 to 20 and two thirds from day 21; the employer reaches 100% on the
three days of carenza, 75% on days 4 to 20 and 100% from day 21 of the net
daily pay.  The carenza is 100% for the first two events of the calendar year,
66% for the third, 50% for the fourth, none from the fifth.

By hand, level IV with two scatti, 1,823.00 a month and 70.1154 a day, sick from
9 to 20 March 2026: eleven weekdays off, 771.27; three of carenza, 210.35; eight
of INPS at 35.0577, 280.46.  The net day is 70.1154 less 9.75667% of
contributions, 63.2745; 75% of it on eight days is 379.65, less 280.46 leaves
99.19, and 99.19 / 0.9024333 = 109.91 before contributions.  The INPS day here
has no ratei of the 13th and 14th, which the run does not know and says.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.mutation.italian_payroll_engine.sickness.cumulation.year.test_serious_illness import (  # noqa: E501
    _day,
    _rules,
)

pytestmark = pytest.mark.census("terziario-confesercenti")

_CCNL = "terziario-confesercenti"
_START = date(2026, 1, 1)


def _sick(first: int, last: int, *, exempt: bool = False) -> SicknessEpisode:
    return SicknessEpisode(
        f"march-{first}",
        date(2026, 3, first),
        date(2026, 3, last),
        short_absence_exempt=exempt,
    )


def _lines(suffix: str, *episodes: SicknessEpisode) -> list[Decimal]:
    result = commercio_run(
        *episodes,
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    return [
        amount
        for index in range(len(episodes))
        for amount in amounts(result, f"2026-03-regular_evt{index}_{suffix}")
    ]


@pytest.mark.parametrize(
    ("line", "amount"),
    [("abs", "771.27"), ("crnz", "210.35"), ("inps", "280.46"), ("intg", "109.91")],
)
def test_a_sickness_of_twelve_days(line: str, amount: str) -> None:
    """The days off, the carenza, the INPS indemnity and the top-up."""
    assert _lines(line, _sick(9, 20)) == [Decimal(amount)]


def test_the_top_up_grows_from_day_21() -> None:
    """2 to 27 March: 15 days at 75% and five at 100% of the net.

    711.84 less 525.87 of INPS, and 316.37 less 233.69: 268.65 / 0.9024333 =
    297.70 on the exact days, 297.69 on the rounded ones.
    """
    assert _lines("intg", _sick(2, 27)) == [Decimal("297.69")]


@pytest.mark.parametrize(
    ("exempt", "third", "fourth", "fifth"),
    [(False, "46.28", "35.06", None), (True, "70.12", "70.12", "70.11")],
    ids=["ordinary", "exempt"],
)
def test_the_carenza_of_five_events(
    third: str, fourth: str, fifth: str | None, *, exempt: bool
) -> None:
    """One day each: 100, 100, 66, 50 and 0%, whole for an exempt cause."""
    episodes = [_sick(day, day, exempt=exempt) for day in (2, 9, 16, 23, 30)]
    last = [] if fifth is None else [Decimal(fifth)]

    assert _lines("crnz", *episodes) == [
        Decimal("70.11"),
        Decimal("70.12"),
        Decimal(third),
        Decimal(fourth),
        *last,
    ]


@pytest.mark.parametrize(
    ("serious", "index", "beyond", "rate"),
    [
        (False, 180, False, "1"),
        (False, 181, True, "1"),
        (True, 181, False, "1"),
        (True, 240, False, "1"),
        (True, 241, True, "1"),
    ],
)
def test_the_comporto_and_the_sixty_paid_days(
    *, serious: bool, index: int, beyond: bool, rate: str
) -> None:
    """180 days of one illness, then 60 at 100% for art. 197."""
    episode = SicknessEpisode(
        "long", _START, _START + timedelta(days=270), serious_illness=serious
    )

    assert _day(_rules(_CCNL), episode, index) == (beyond, Decimal(rate))
