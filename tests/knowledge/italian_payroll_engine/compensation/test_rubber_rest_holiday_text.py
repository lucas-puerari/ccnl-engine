"""Signed base Arts. 15 and 19, PDF pp. 41 and 45.

When Epiphany falls on the Tuesday rest day, absent an employer-declared
move, level I gets one extra daily quota including the EUR 30 result
substitute: (EUR 1,614.73 + EUR 30) / 25 = EUR 65.79.
The contract does not itself establish 4 November as a holiday; its future list is open.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import IndividualElement, Weekday
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_epiphany_on_tuesday_compensatory_rest() -> None:
    """The rest day, not only Sunday, triggers the additional quota."""
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        weekly_rest_day=Weekday.TUESDAY,
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("sunday_holiday_")
        ),
        Decimal(0),
    ) == Decimal("65.79")


def test_article_nineteen_pay_elements_enter_the_holiday_quota() -> None:
    """Art. 19 cc. 1-2, base PDF p. 45: the monthly pay and result substitute.

    At level I the EUR 1,614.73 minimum, EUR 30 result substitute and a
    caller-stated EUR 20 individual merit sum give (1,614.73 + 30 + 20) / 25
    = EUR 66.59, not EUR 64.59 for the minimum alone.
    """
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={
            "level_code": "I",
            "individual_elements": (IndividualElement("merito", Decimal(20)),),
        },
        weekly_rest_day=Weekday.TUESDAY,
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("sunday_holiday_")
        ),
        Decimal(0),
    ) == Decimal("66.59")


def test_article_nineteen_seniority_enters_daily_pay() -> None:
    """One signed Art. 23 biennial increment of 10.33 adds 10.33/25 = 0.41.

    At level I the holiday quota is (1614.73 + 30 + 10.33) / 25 = 66.20.
    """
    result = run(
        "regular",
        1,
        hired=date(2023, 1, 1),
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        weekly_rest_day=Weekday.TUESDAY,
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("sunday_holiday_")
        ),
        Decimal(0),
    ) == Decimal("66.20")


def test_epiphany_moved_instead_of_paid_on_rest_day() -> None:
    """Art. 15 par. A c. 2: 'qualora non si proceda a spostamento'.

    The employer states a moved Epiphany in the period facts: the EUR 65.79
    daily quota gives way to a compensatory rest day, not double payment.
    """
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        weekly_rest_day=Weekday.TUESDAY,
        facts={"holidays_as_permit": ("01-06",)},
    )
    assert not [
        item for item in result.pay_items if item.item_id.startswith("sunday_holiday_")
    ]


def test_abolished_fourth_november_on_wednesday_rest() -> None:
    """The old national celebration does not produce a CCNL quota."""
    result = run(
        "regular",
        11,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        weekly_rest_day=Weekday.WEDNESDAY,
    )
    assert not [
        item for item in result.pay_items if item.item_id.startswith("sunday_holiday_")
    ]
