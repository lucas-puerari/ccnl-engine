"""Selection and valuation of additive sickness bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import (
    SickDayKind,
    SickDaySegment,
    _Day,
    _integrated_day,
)
from italian_payroll_engine.sickness.fund.rules import no_fund_additions
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.pay.share.rules import share_integration
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("panificazione-assipan")
_RULES = present(present(_CCNL.work_rules).sickness_rules)
_ADDITIONS = present(_RULES.no_fund_additions)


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


@pytest.mark.parametrize("selected", [False, True])
def test_day_uses_the_selected_method(selected: bool) -> None:
    """The additive path discards target rates and does not restore lost INPS pay."""
    zero = Decimal(0)
    statutory = Decimal(".20")
    day = _Day(SickDayKind.INDEMNIFIED, statutory, statutory)
    rules = SickPayRules(
        load_sick_pay_rates(),
        True,
        _RULES,
        indemnity_additions=_ADDITIONS if selected else None,
        additions_recognised=True,
    )
    actual = _integrated_day(
        day,
        rules,
        CcnlDay(False, Decimal(1), zero),
        4,
        paid=True,
        lost=Decimal(".30"),
        stay=zero,
    )
    assert actual.inps_rate == statutory
    assert actual.worker_rate == (Decimal(".45") if selected else Decimal(".70"))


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
