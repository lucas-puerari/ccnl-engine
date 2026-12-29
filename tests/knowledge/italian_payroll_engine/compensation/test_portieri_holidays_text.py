"""Portieri Confedilizia, art. 79 c. 4 and its note: the holidays paid apart.

Agreement of 30 October 2025, PDF p. 56.  A holiday on the weekly rest, "sia
esso cadente di domenica o in altro giorno della settimana", gives "una giornata
di retribuzione contrattuale (1/26 della retribuzione mensile [...])"; so does
one in a sickness, an injury or a maternity, "al netto di quanto corrisposto per
tale giornata dagli istituti assicuratori nei casi di infortunio o maternità".
The worker called "in una delle quattro giornate (S. Giuseppe, Ascensione,
Corpus Domini e S. Pietro e Paolo)" is due "la normale paga in denaro (1/26
[...])"; or a rest day in its place.

A day of an A3 with two scatti is 1,379.32 / 26 = 53.05; of a C4, 1,539.27 / 26 =
59.20.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_SICK = SicknessEpisode("s", date(2026, 6, 1), date(2026, 6, 10))


@pytest.mark.parametrize(
    ("level", "number", "paid"),
    [("A3", 3, "53.05"), ("C4", 3, "59.20"), ("A3", 6, "106.10"), ("A3", 4, None)],
    ids=["san-giuseppe", "san-giuseppe-c4", "corpus-domini-and-peter", "none"],
)
def test_the_former_festivities(level: str, number: int, paid: str | None) -> None:
    """One day in March, two in June 2026 (the 4th and the 29th), none in April."""
    result = month(level, number)

    assert item(result, "further_holiday") == (None if paid is None else Decimal(paid))
    told = [i for i in result.issues if i.code == "former_festivity_paid"]
    assert [i.blocks for i in told] == ([] if paid is None else [False])


def test_a_rest_day_in_place_of_the_pay() -> None:
    """The employer gave a rest day for 19 March: nothing is paid."""
    result = month("A3", 3, as_permit=("03-19",))

    assert item(result, "further_holiday") is None


def test_the_patron_saint_of_rome() -> None:
    """On 29 June Rome has a holiday, so June pays Corpus Domini alone."""
    assert item(month("A3", 6, patron="06-29"), "further_holiday") == Decimal("53.05")


def test_a_holiday_on_the_weekly_rest() -> None:
    """1 November 2026 is a Sunday: 1/26 beside the month."""
    assert item(month("A3", 11), "sunday_holiday") == Decimal("53.05")


@pytest.mark.parametrize(
    ("level", "paid"), [("A3", "106.10"), ("C4", "118.41"), ("B1", "119.75")]
)
def test_a_holiday_in_a_sickness(level: str, paid: str) -> None:
    """Sick from 1 to 10 June: 2 June is paid whole, Corpus Domini is not worked.

    With 29 June the month pays two days: a B1, paid by the hour, a sixth of 40
    hours for each, 2 x 1,553.70 / 173 x 6.67 = 119.75.
    """
    assert item(month(level, 6, _SICK), "further_holiday") == Decimal(paid)


def test_the_sickness_beside_the_holiday() -> None:
    """The nine working days leave the pay: 9 x 53.0508 = 477.45."""
    result = month("A3", 6, _SICK)

    assert item(result, "2026-06-regular_evt0_abs") == Decimal("477.45")
