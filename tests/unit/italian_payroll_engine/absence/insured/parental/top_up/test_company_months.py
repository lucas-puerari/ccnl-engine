"""The months of parental leave the employer alone pays, and who has them.

Monthly pay 3000, 100 a day: a company day at 30% is 30.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    ParentalTopUp,
    company_integration,
    rule_for_child,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.types import present

_PAY = MonthPay(
    MonthlyPayChain(Decimal(3000), Decimal(0), ()),
    DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
    0,
    Decimal(0),
)
_FIRST = date(2026, 3, 1)
_UNPAID, _PAID = Decimal(0), Decimal("0.3")


def _rule(**changes: object) -> ParentalTopUp:
    """Return two days at 80%, then three of the company at 30%.

    Returns:
        The clause with ``changes``.
    """
    return ParentalTopUp.model_validate({
        "rate": "0.8",
        "max_days": 2,
        "only_standard_rate": True,
        "company_months": {"rate": "0.3", "max_days": 3},
        "provenance": {"status": "missing"},
        **changes,
    })


def _days(*rates: Decimal | None) -> list[tuple[date, Decimal | None]]:
    return [(_FIRST + timedelta(days=i), rate) for i, rate in enumerate(rates)]


@pytest.mark.parametrize(
    ("before", "first", "rates", "due"),
    [
        (2, 0, (_UNPAID,) * 2, (2, "60.00")),
        (0, 0, (_UNPAID,) * 4, (2, "60.00")),
        (2, 0, (_UNPAID,) * 4, (3, "90.00")),
        (4, 0, (_UNPAID,) * 4, (1, "30.00")),
        (5, 0, (_UNPAID,) * 4, (0, "0")),
        (2, 1, (_UNPAID,) * 4, (2, "60.00")),
        (1, 0, (_PAID, _PAID, _UNPAID), (1, "30.00")),
        (2, 0, (_PAID,) * 5 + (_UNPAID,) * 2, (2, "60.00")),
        (2, 0, (None, _UNPAID), (1, "30.00")),
    ],
    ids=[
        "after-the-cap",
        "cap-in-the-event",
        "own-cap",
        "one-left",
        "used",
        "earlier-month",
        "after-paid-days",
        "paid-days-use-nothing",
        "unknown-rate",
    ],
)
def test_the_days_between_the_two_caps(
    before: int,
    first: int,
    rates: tuple[Decimal | None, ...],
    due: tuple[int, str],
) -> None:
    """Days three to five of the clause, those of the law left out."""
    start = _FIRST + timedelta(days=first)
    found = company_integration(_days(*rates), before, start, _rule(), _PAY)

    assert found == (due[0], Decimal(due[1]))


@pytest.mark.parametrize("rule", [None, _rule(company_months=None)])
def test_nothing_without_company_months(rule: ParentalTopUp | None) -> None:
    """No clause or none of the company."""
    found = company_integration(_days(_UNPAID), 2, _FIRST, rule, _PAY)

    assert found == (0, Decimal(0))


def test_the_sum_is_rounded_once() -> None:
    """Three days of 1000.60 / 30 x 30% are 30.018: 30.02, not 3 x 10.01."""
    chain = MonthlyPayChain(Decimal("1000.60"), Decimal(0), ())
    pay = MonthPay(chain, _PAY.quota, 0, Decimal(0))

    found = company_integration(_days(*(_UNPAID,) * 3), 2, _FIRST, _rule(), pay)

    assert found == (3, Decimal("30.02"))


def test_the_company_months_follow_a_cap() -> None:
    """Without one there is no day they start from."""
    with pytest.raises(ValidationError, match="follow the max_days of the top-up"):
        _rule(max_days=None)
    assert _rule(max_days=None, company_months=None).max_days is None


def test_a_day_known_to_be_unpaid_is_covered() -> None:
    """Zero and not ``None``, from the first day, by company months alone."""
    rule = _rule(valid_from="2026-03-01")

    assert rule.covers(_FIRST, _UNPAID, _PAID)
    assert rule.covers(_FIRST, _PAID, _PAID)
    assert not rule.covers(_FIRST, None, _PAID)
    assert not rule.covers(_FIRST, Decimal("0.8"), _PAID)
    assert not rule.covers(date(2026, 2, 28), _UNPAID, _PAID)
    assert not _rule(company_months=None).covers(_FIRST, _UNPAID, _PAID)


@pytest.mark.parametrize(
    ("single", "standard_only", "stated", "takes"),
    [
        (True, True, False, False),
        (True, True, True, True),
        (True, False, False, True),
        (False, True, False, True),
    ],
)
def test_the_parent_of_the_clause(
    *, single: bool, standard_only: bool, stated: bool, takes: bool
) -> None:
    """A single parent is out of the standard months unless the clause says so."""
    event = ParentalLeaveEvent(
        _FIRST,
        _FIRST,
        date(2025, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
        single_parent=single,
    )
    rule = _rule(only_standard_rate=standard_only, single_parent=stated)

    assert rule.takes(event) is takes


def test_the_age_of_the_child() -> None:
    """Six years from 29 February 2020, or from the entry on 10 March 2021."""
    rule = _rule(child_age_years=6)
    born = ParentalLeaveEvent(
        _FIRST, _FIRST, date(2020, 2, 29), ParentalLeaveTaken(0, 0, 0)
    )
    entered = replace(born, entered_family_on=date(2021, 3, 10))

    ended = present(rule_for_child(rule, born))

    assert ended.valid_until == date(2026, 2, 28)
    assert ended.covers(date(2026, 2, 27), _PAID, _PAID)
    assert not ended.covers(date(2026, 2, 28), _PAID, _PAID)
    assert present(rule_for_child(rule, entered)).valid_until == date(2027, 3, 10)
    ageless = _rule()
    assert rule_for_child(ageless, born) is ageless
    assert rule_for_child(None, born) is None
