"""Selection and valuation of additive sickness bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.fund.rules import no_fund_additions
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.pay.share.rules import share_integration

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("panificazione-assipan")
assert _CCNL.work_rules is not None
_RULES = _CCNL.work_rules.sickness_rules
assert _RULES is not None
_ADDITIONS = _RULES.no_fund_additions
assert _ADDITIONS is not None


@pytest.mark.parametrize(
    ("choice", "selected"), [("ordinary", False), ("unestablished", True)]
)
def test_fund_absence_is_a_distinct_choice(choice: str, selected: bool) -> None:
    """Membership is not evidence that the region never established a fund."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=_CCNL),
            request=SimpleNamespace(
                employer=SimpleNamespace(options={"regional_sickness_fund": choice})
            ),
        ),
    )
    assert no_fund_additions(None, ctx) is None
    assert (
        no_fund_additions(_RULES.model_copy(update={"no_fund_additions": None}), ctx)
        is None
    )
    assert no_fund_additions(_RULES, ctx) is (_ADDITIONS if selected else None)


@pytest.mark.parametrize(
    ("day", "expected"), [(1, "0"), (4, ".25"), (20, ".25"), (21, ".30")]
)
def test_addition_bands_use_chain_days(day: int, expected: str) -> None:
    """The rate changes on the day after the inclusive end of the first band."""
    assert _ADDITIONS.rate_at(day) == Decimal(expected)


@pytest.mark.parametrize(
    ("recognised", "rate", "expected"),
    [
        (True, ".50", ".75"),
        (False, ".50", ".50"),
        (True, "0", "0"),
    ],
)
def test_only_an_actually_indemnified_day_gets_the_addition(
    recognised: bool, rate: str, expected: str
) -> None:
    """Neither an unrecognised episode nor an uncovered day gets the fraction."""
    rules = SickPayRules(load_sick_pay_rates(), True, _RULES)
    assert rules.additive_rate(4, Decimal(rate)) is None
    rules = SickPayRules(
        load_sick_pay_rates(),
        True,
        _RULES,
        indemnity_additions=_ADDITIONS,
        additions_recognised=recognised,
    )
    assert rules.additive_rate(4, Decimal(rate)) == Decimal(expected)


def test_the_insurer_amount_is_not_subtracted_from_the_addition() -> None:
    """EUR 100 ordinary pay yields EUR 25 whatever the actual indemnity."""
    day = date(2026, 6, 1)
    segment = SickDaySegment(
        day, day, 4, SickDayKind.INDEMNIFIED, Decimal(".50"), Decimal(".75")
    )
    rules = SickPayRules(
        load_sick_pay_rates(), True, _RULES, indemnity_additions=_ADDITIONS
    )
    assert share_integration(segment, rules, Decimal(100), Decimal(43)) == Decimal(25)
