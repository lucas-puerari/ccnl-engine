"""The notice indemnity a worker who resigns without notice owes.

Poste Italiane level D (art. 83): a resignation owes one month of notice,
2,147.715 a month, 2,147.72.  A resignation received and effective on
31 January 2026 works none of it.

- Not stated whether the employer withholds it: the issue names the fact.
- Not withheld: a nil final decision, the net unchanged.
- Withheld: a provisional decision of 2,147.72 and a line of 2,147.72 on
  the net, 2,538.25 - 2,147.72 = 390.53; gross and employer cost unchanged,
  no base moves.
- Hired on 26 January: the net of the run, 361.68, is withheld and the
  rest is reported as owed.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.termination.notice.debt import services
from italian_payroll_engine.termination.notice.debt.services import (
    owed_by_worker,
    withhold_worker_debt,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ENDED = date(2026, 1, 31)
_LINE = "notice_worker_debt_2026-01-regular"


def test_a_net_of_zero_withholds_nothing() -> None:
    """No line and the whole debt reported; the context is never read."""
    items, entries, issues = withhold_worker_debt(
        cast("RunContext", None), (), Decimal(5)
    )

    assert (items, entries) == ((), ())
    assert [i.code for i in issues] == ["notice_worker_debt_residual"]
    assert "owes 5 " in issues[0].message


def test_owed_by_worker_sums_the_withheld_decisions_only() -> None:
    """Other notice decisions and other capabilities add nothing."""

    def decision(capability: str, reason: str, amount: str) -> CalculationDecision:
        return CalculationDecision(
            capability=capability,
            status=CalculationStatus.PROVISIONAL,
            reason_code=reason,
            rule="r",
            rule_version="1",
            inputs={},
            amount=Decimal(amount),
        )

    decisions = (
        decision("termination_notice", "notice_withheld_from_worker", "10"),
        decision("termination_notice", "notice_indemnity_due", "5"),
        decision("personal_withholdings", "notice_withheld_from_worker", "7"),
    )
    assert owed_by_worker(decisions) == Decimal(10)
    assert owed_by_worker(()) == Decimal(0)


def test_the_statement_must_be_a_bool() -> None:
    """A string is refused."""
    with pytest.raises(InvalidInputError, match="withheld_from_worker"):
        NoticeIndemnityEvent(_ENDED, withheld_from_worker="yes")  # type: ignore[arg-type]


def test_no_decision_owes_a_decimal_zero() -> None:
    """The amount is money, also when there is nothing to sum."""
    assert isinstance(owed_by_worker(()), Decimal)


def test_a_covered_debt_posts_one_line_and_leaves_nothing_owed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """300 out of a net of 1,000: one line of one unit, under its policy."""
    monkeypatch.setattr(services, "run_net", lambda _: Decimal(1000))
    ctx = SimpleNamespace(
        run_id="2026-01-regular",
        resolver=bundled_policies(),
        policy_context=PolicyContext(year=2026, as_of=date(2026, 1, 1)),
        cp=CompetencePeriod(year=2026, month=1),
        request=SimpleNamespace(payment_date=_ENDED),
    )

    items, entries, issues = withhold_worker_debt(
        cast("RunContext", ctx), (), Decimal(300)
    )

    assert [(i.item_id, i.quantity, i.amount) for i in items] == [
        (_LINE, Decimal(1), Decimal(300))
    ]
    (entry,) = entries
    assert entry.amount == Decimal(300)
    assert entry.policy_decision_id
    assert issues == ()
