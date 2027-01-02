"""Direct checks of an unpaid parent's deduction and lost in-kind TFR."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.absence.insured.handlers import _decision
from italian_payroll_engine.absence.insured.parental.unpaid import handlers
from italian_payroll_engine.absence.insured.parental.unpaid.handlers import (
    post_unpaid_leave,
)
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus
from tests.integration.italian_payroll_engine.absence.insured.recall import (
    test_handlers as recall,
)
from tests.unit.italian_payroll_engine.absence.insured.public.builders import context
from tests.unit.italian_payroll_engine.compensation.allowance.hourly import (
    test_hourly as hourly_cases,
)

_FIRST, _SECOND = date(2026, 3, 2), date(2026, 3, 3)


@pytest.mark.parametrize(
    ("room", "equivalent", "cash", "kind"),
    [
        (None, False, 240, 20),
        (60, False, 60, 5),
        (0, False, 0, 0),
        (None, True, 240, 20),
    ],
)
def test_parental_deduction_takes_the_matching_in_kind_share(
    room: int | None,
    *,
    equivalent: bool,
    cash: int,
    kind: int,
) -> None:
    """Two of 26 days take 240 cash and 20 in kind; a 60 cap takes only 5 in kind."""
    ctx = context()
    terms = ctx.insured
    assert terms is not None
    board = Allowance(
        code="board",
        description="Board in kind",
        monthly=hourly_cases._series("260"),
        in_kind=True,
    )
    chain = replace(recall._PAY.chain, allowances=((board, Decimal(260)),))
    quota = replace(
        recall._PAY.quota,
        ordinary_days={_FIRST: (_FIRST, _SECOND)} if equivalent else {},
    )
    pay = replace(
        recall._PAY,
        chain=chain,
        quota=quota,
        room=None if room is None else Decimal(room),
    )
    terms = replace(terms, pay=pay, rule="ccnl/fixture", rule_version="1")
    end = _FIRST if equivalent else _SECOND
    with patch.object(handlers, "_decision", wraps=_decision) as decided:
        result = post_unpaid_leave(
            "parental_leave", terms, pay, (_FIRST, end), replace(ctx, insured=terms)
        )
    insured = decided.call_args.args[3]
    assert insured.days == 0  # The insurer pays no day of this leave.
    assert insured.units == Decimal(2)
    assert (result.inps_delta, result.irpef_delta, result.tfr_delta) == (
        Decimal(-cash),
        Decimal(-cash),
        Decimal(-cash - kind),
    )
    assert result.cover is (DayCover.NOBODY if cash else DayCover.EMPLOYER)
    if cash:
        (item,) = result.items
        assert item.item_id == f"{ctx.evt_id}_abs"
        assert (item.kind, item.amount, item.quantity) == (
            "absence_deduction",
            Decimal(cash),
            Decimal(2),
        )
    else:
        assert result.items == []
    (decision,) = result.decisions
    assert (
        decision.rule,
        decision.rule_version,
        decision.status,
        decision.capability,
    ) == ("ccnl/fixture", "1", CalculationStatus.FINAL, "parental_leave")
    assert decision.amount == Decimal(0)
    assert decision.inputs["first_day"] == "2026-03-02"
    assert decision.inputs["last_day"] == end.isoformat()
    assert decision.inputs["deduction"] == Decimal(cash)
    assert decision.inputs["indemnity_advanced"] == "no"
