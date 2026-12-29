"""Three clauses of the trasferta article of Metalmeccanica Federmeccanica.

Definitive text of 22 November 2025, Section four, Title I art. 7 (pp. 56-57):
the amounts "maggiorati del 10 per cento" in the high mountains or underground,
the travel time outside the working hours at 85% of the pay, the allowance of a
worker ill away "per un periodo massimo di giorni 10".

Amounts from 1 June 2026: 51.29 a whole day, 13.13 a meal, 25.03 a night.  A
C3 with one scatto has 2,241.07 a month, 12.954 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_ZERO = Decimal(0)


def _away(
    days: int = 1,
    *,
    meals: int = 2,
    overnight: bool = True,
    travel_hours: Decimal | None = _ZERO,
    harsh_site: bool = False,
    sick_days: int = 0,
    sick_days_before: int = 0,
) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        date(2026, 9, 7),
        days,
        outside_municipality=True,
        meals_lodging="none",
        meals=meals,
        overnight=overnight,
        travel_hours=travel_hours,
        harsh_site=harsh_site,
        sick_days=sick_days,
        sick_days_before=sick_days_before,
    )


def _allowance(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if isinstance(i, TravelAllowanceItem)),
        _ZERO,
    )


def _taxable(result: PeriodResult) -> Decimal | None:
    return next(
        d.amount for d in result.decisions if d.capability == "travel_allowance"
    )


def _tfr(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account == AccountKind.TFR_ACCRUAL
        ),
        _ZERO,
    )


@pytest.mark.parametrize(
    ("meals", "overnight", "amount"),
    [
        pytest.param(1, False, "14.44", id="meal"),
        pytest.param(0, True, "27.53", id="night"),
        pytest.param(2, True, "56.42", id="whole"),
    ],
)
def test_the_harsh_site_raises_each_amount(
    meals: int, overnight: bool, amount: str
) -> None:
    """13.13 x 1.1 = 14.443; 25.03 x 1.1 = 27.533; 51.29 x 1.1 = 56.419."""
    result = run(9, _away(meals=meals, overnight=overnight, harsh_site=True))

    assert _allowance(result) == Decimal(amount)


def test_two_meals_of_a_harsh_site_are_two_raised_amounts() -> None:
    """14.44 x 2 = 28.88: each amount of the table is raised."""
    result = run(9, _away(meals=2, overnight=False, harsh_site=True))

    assert _allowance(result) == Decimal("28.88")


def test_the_travel_hours_are_wage() -> None:
    """12.954 x 3 x 85% = 33.03, on top of the 51.29 and taxed whole.

    51.29 is 4.81 above the exempt 46.48: the taxable part is 4.81 + 33.03 =
    37.84.  Nothing enters the TFR base; the accrual loses only the 0.5% due
    on what is subject to contributions, 37.84 x 0.5% = 0.19.
    """
    result = run(9, _away(travel_hours=Decimal(3)))

    assert _allowance(result) == Decimal("84.32")
    assert _taxable(result) == Decimal("37.84")
    assert _tfr(run(9)) - _tfr(result) == Decimal("0.19")


def test_the_travel_hours_alone() -> None:
    """A day without a meal or a night away pays the three hours only."""
    result = run(9, _away(meals=0, overnight=False, travel_hours=Decimal(3)))

    assert _allowance(result) == Decimal("33.03")
    assert _taxable(result) == Decimal("33.03")


def _unstated(result: PeriodResult) -> list[bool]:
    return [i.blocks for i in result.issues if i.code == "travel_hours_unstated"]


def test_the_travel_hours_not_stated_raise_a_notice() -> None:
    """The allowance is right by itself: 51.29, with a notice that blocks nothing."""
    result = run(9, _away(travel_hours=None), roles=frozenset())

    assert _allowance(result) == Decimal("51.29")
    assert _unstated(result) == [False]
    assert not _unstated(run(9, _away(), roles=frozenset()))


def test_the_personale_direttivo_has_no_pay_for_the_travel() -> None:
    """The role has the allowance alone, 51.29; an A1 gets no notice either."""
    role = frozenset({"personale_direttivo"})
    held = run(9, _away(travel_hours=Decimal(3)), level="B2", roles=role)
    unstated = _away(travel_hours=None)

    assert _allowance(held) == Decimal("51.29")
    assert not _unstated(run(9, unstated, level="B2", roles=role))
    assert not _unstated(run(9, unstated, level="A1", roles=frozenset()))
    assert not _unstated(run(9, unstated, level="B3", category=WorkerCategory.QUADRO))
    assert _unstated(run(9, unstated, level="B2", roles=frozenset())) == [False]


def test_a_day_without_allowance_asks_for_the_travel_hours() -> None:
    """All refunded: 0.00 is due, so a C3 must state the hours, an A1 not."""
    refunded = _away(meals=0, overnight=False, travel_hours=None)

    with pytest.raises(MissingRuleError, match="travel_hours"):
        run(9, refunded, roles=frozenset())
    assert _allowance(run(9, refunded, level="A1", roles=frozenset())) == 0


def test_the_illness_away_is_paid_ten_days() -> None:
    """14 days away, twelve of them ill: 2 + 10 = 12 days, 615.48."""
    result = run(9, _away(14, sick_days=12))

    assert _allowance(result) == Decimal("615.48")
    assert _allowance(run(9, _away(10, sick_days=10))) == Decimal("512.90")


def test_the_travel_hours_are_of_each_day() -> None:
    """Out and back, two days with three hours each: 33.03 x 2 = 66.06."""
    result = run(9, _away(2, meals=0, overnight=False, travel_hours=Decimal(3)))

    assert _allowance(result) == Decimal("66.06")


def test_two_events_of_one_illness_pay_ten_days() -> None:
    """Eight days, then five with the eight stated: 8 + 2 = 10 days, 512.90."""
    events = (_away(8, sick_days=8), _away(5, sick_days=5, sick_days_before=8))

    assert _allowance(run(9, *events)) == Decimal("512.90")


def test_the_days_already_paid_count() -> None:
    """Six days paid in August leave four of the seven of September: 205.16."""
    result = run(9, _away(7, sick_days=7, sick_days_before=6))

    assert _allowance(result) == Decimal("205.16")
    assert not _allowance(run(9, _away(3, sick_days=3, sick_days_before=10)))


def test_more_days_ill_than_away_are_refused() -> None:
    """The days of illness are part of the days away."""
    with pytest.raises(InvalidInputError, match="sick_days"):
        _away(2, sick_days=3)
