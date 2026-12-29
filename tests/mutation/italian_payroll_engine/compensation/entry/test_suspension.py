"""The days an entry pay was suspended for.

Logistica, craft section art. 5: suspended for the contracts of 1 August 2023
to 31 March 2024.
"""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.apprenticeship.models import UnderClassificationPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import EntryPay
from italian_payroll_engine.compensation.entry.rules import entry_level
from italian_payroll_engine.errors import InvalidInputError

_FIRST, _LAST = date(2023, 8, 1), date(2024, 3, 31)
_PERIODS = (UnderClassificationPeriod(months_from=0, months_until=12, levels_below=1),)


def test_the_first_and_the_last_day_are_suspended() -> None:
    """The day before the first and the day after the last are not."""
    rule = EntryPay(periods=_PERIODS, suspended_from=_FIRST, suspended_until=_LAST)
    assert rule.suspended_on(_FIRST)
    assert rule.suspended_on(_LAST)
    assert not rule.suspended_on(date(2023, 7, 31))
    assert not rule.suspended_on(date(2024, 4, 1))


def test_a_rule_never_suspended() -> None:
    """Without the two days no hire is suspended."""
    assert not EntryPay(periods=_PERIODS).suspended_on(_FIRST)


def test_one_day_may_be_suspended() -> None:
    """The same first and last day hold that day."""
    rule = EntryPay(periods=_PERIODS, suspended_from=_FIRST, suspended_until=_FIRST)
    assert rule.suspended_on(_FIRST)


def test_a_suspension_needs_both_days_in_order() -> None:
    """One day alone, or the last before the first, is refused."""
    with pytest.raises(ValidationError, match="error, suspended_from and suspended_u"):
        EntryPay(periods=_PERIODS, suspended_from=_FIRST)
    with pytest.raises(ValidationError, match="go together"):
        EntryPay(periods=_PERIODS, suspended_until=_LAST)
    with pytest.raises(ValidationError, match=r"\(2023-08-01\) must not precede"):
        EntryPay(periods=_PERIODS, suspended_from=_LAST, suspended_until=_FIRST)


def test_a_suspended_hire_is_refused() -> None:
    """The error names the CCNL, the day and the input."""
    rule = EntryPay(periods=_PERIODS, suspended_from=_FIRST, suspended_until=_LAST)
    ccnl = load_ccnl("logistica-trasporto-confetra").model_copy(
        update={"entry_pay": rule}
    )
    level = ccnl.level_by_code("3")
    with pytest.raises(InvalidInputError) as caught:
        entry_level(ccnl, level, True, _LAST, date(2024, 4, 1))
    assert "logistica-trasporto-confetra was suspended on 2024-03-31" in str(
        caught.value
    )
    assert caught.value.field == "Permanent.entry_pay"
    paid = entry_level(ccnl, level, True, date(2024, 4, 1), date(2024, 4, 1))
    assert paid.code != "3"
