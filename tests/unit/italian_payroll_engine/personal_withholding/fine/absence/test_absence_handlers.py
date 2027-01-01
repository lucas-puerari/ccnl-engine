"""The fine for an unjustified absence in the run (Turismo art. 139 c. 2).

Level 4 in March 2026, 1,660.69: a day is a 26th, 63.8727, and an hour a 172nd.
One day caps the fine at 5%, 3.19; the three hours of art. 138 are 28.97 and
the four of the law 38.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.personal_withholding.fine.rules import (
    CcnlFineCap,
    ccnl_cap,
    lower_cap,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN

if TYPE_CHECKING:
    from italian_payroll_engine.personal_withholding.fine.models import FineCap
    from italian_payroll_engine.working_time.hourly.policies import HourlyBase

pytestmark = pytest.mark.census("turismo-federalberghi")

_DAY = date(2026, 3, 10)


def _clause(rule: str, ceiling: str | None) -> CcnlFineCap:
    work = load_ccnl(MAIN).work_rules
    assert work is not None
    (hours,) = work.fine_caps
    ceilings = None if ceiling is None else _share(hours, ceiling)
    return CcnlFineCap(_share(hours, rule), ceiling=ceilings)


def _share(cap: FineCap, share: str) -> FineCap:
    return cap.model_copy(update={"hours": None, "daily_share": Decimal(share)})


@pytest.mark.parametrize(
    ("rule", "ceiling", "used", "amount"),
    [
        ("0.5", None, "0.5", "50.00"),
        ("0.5", "0.4", "0.4", "40.00"),
        ("0.5", "0.6", "0.5", "50.00"),
    ],
)
def test_the_lower_of_the_two_caps(
    rule: str, ceiling: str | None, used: str, amount: str
) -> None:
    """A day of 100: the ceiling counts only when it is below the rule."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    base = cast("HourlyBase", SimpleNamespace(monthly=Decimal(2600)))
    event = DisciplinaryFineEvent(_DAY, Decimal(60), True, 5)

    cap, found = lower_cap(_clause(rule, ceiling), event, terms, base)

    assert cap.daily_share == Decimal(used)
    assert found == Decimal(amount)


def test_a_cap_without_a_day_of_pay_is_left_open() -> None:
    """The rule and no amount, whatever the ceiling."""
    base = cast("HourlyBase", SimpleNamespace(monthly=Decimal(2600)))
    event = DisciplinaryFineEvent(_DAY, Decimal(60), True, 5)

    cap, found = lower_cap(_clause("0.5", "0.4"), event, HourlyTerms(), base)

    assert (cap.daily_share, found) == (Decimal("0.5"), None)


def test_past_the_bands_the_ceiling_is_the_only_cap() -> None:
    """Six days: the three hours are the rule, and nothing is left to ask."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    cap = ccnl_cap(DisciplinaryFineEvent(_DAY, Decimal(5), True, 6), terms)

    assert cap is not None
    assert cap.rule.hours == Decimal(3)
    assert (cap.absence_rule, cap.ceiling) == (None, None)


@pytest.mark.parametrize(
    ("absence", "one_day"), [(None, "0.05"), (True, "0.05"), (False, None)]
)
def test_the_three_hours_hold_until_the_days_are_stated(
    absence: bool | None, one_day: str | None
) -> None:
    """The cap of one day stands beside them, unless the fine is another."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    cap = ccnl_cap(DisciplinaryFineEvent(_DAY, Decimal(5), absence), terms)

    assert cap is not None
    assert cap.rule.hours == Decimal(3)
    share = None if cap.absence_rule is None else cap.absence_rule.daily_share
    assert share == (None if one_day is None else Decimal(one_day))


def test_the_stated_days_have_the_three_hours_as_the_ceiling() -> None:
    """Two days, a tenth of a day of pay, and nothing to ask."""
    terms = HourlyTerms(ccnl=load_ccnl(MAIN), level_code="4")
    cap = ccnl_cap(DisciplinaryFineEvent(_DAY, Decimal(5), True, 2), terms)

    assert cap is not None
    assert (cap.rule.hours, cap.rule.daily_share) == (None, Decimal("0.10"))
    assert cap.absence_rule is None
    assert cap.ceiling is not None
    assert cap.ceiling.hours == Decimal(3)


@pytest.mark.parametrize("absence", [None, False])
def test_the_days_need_an_unjustified_absence(absence: bool | None) -> None:
    """They say nothing of another fine."""
    with pytest.raises(InvalidInputError) as raised:
        DisciplinaryFineEvent(_DAY, Decimal(5), absence, 2)
    assert raised.value.field == "DisciplinaryFineEvent.absence_days"
    assert raised.value.feature == "disciplinary_fine"
    assert str(raised.value).startswith(
        "DisciplinaryFineEvent.absence_days are those of an unjustified_absence"
    )
