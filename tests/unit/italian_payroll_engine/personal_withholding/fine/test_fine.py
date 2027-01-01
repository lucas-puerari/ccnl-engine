"""The disciplinary fine, withheld from the net pay up to four hours of pay.

Art. 7 c. 4 L. 300/1970: "la multa non può essere disposta per un importo
superiore a quattro ore della retribuzione base".  Commercio level 4 in
January 2026: 1783.75 a month over the divisor 168 = 10.6176 an hour, four
hours 42.4702 -> 42.47.  The fine lowers neither the taxable income nor the
INPS base (maintainer decision of 22 December 2026): the run differs from
the same run without it in the net alone.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.personal_withholding.fine.handlers import (
    CAP_HOURS,
    FINE_WITHHELD,
    _handle_disciplinary_fine,
)
from italian_payroll_engine.personal_withholding.fine.services import (
    fine_due,
    withhold_fine,
)
from italian_payroll_engine.personal_withholding.net.services import withhold_in_turn
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.personal_withholding.net.services import NetPostings

pytestmark = pytest.mark.legal_scenario

_DAY = date(2026, 1, 15)
_FEATURE = "disciplinary_fine"


@pytest.mark.census("forze-polizia-ordinamento-civile")
@pytest.mark.parametrize("has_pay", [True, False])
def test_police_fine_is_capped_on_fixed_monthly_pay(has_pay: bool) -> None:
    """The limit on EUR 3,000 is EUR 500 without any hourly divisor."""
    chain = MonthlyPayChain(base=Decimal(2850), seniority=Decimal(150), allowances=())
    terms = HourlyTerms(
        ccnl=load_ccnl("forze-polizia-ordinamento-civile"),
        level_code="AGENTE",
        month_chain=chain if has_pay else None,
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=terms))
    effect = _handle_disciplinary_fine(DisciplinaryFineEvent(_DAY, Decimal(600)), ctx)
    (decision,) = effect.decisions
    assert decision.amount == (Decimal(500) if has_pay else Decimal(600))
    assert decision.source is not None
    assert effect.issues[0].code == (
        "disciplinary_fine_above_cap" if has_pay else "disciplinary_fine_cap_unchecked"
    )


def test_an_underived_hourly_base_withholds_the_fine_unchecked() -> None:
    """No CCNL to derive the hourly base from: the fine as stated, a notice."""
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=HourlyTerms()))
    effect = _handle_disciplinary_fine(DisciplinaryFineEvent(_DAY, Decimal(80)), ctx)

    (decision,) = effect.decisions
    assert decision.amount == Decimal(80)
    assert decision.inputs == {"fine": Decimal(80), "withheld": Decimal(80)}
    assert decision.rule == "ccnl:disciplinary_fine"
    assert decision.rule_version == "none"
    (issue,) = effect.issues
    assert issue.code == "disciplinary_fine_cap_unchecked"
    assert issue.blocks is False
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.capability == _FEATURE
    assert issue.message == (
        "the CCNL hourly base cannot be derived on 2026-01-15: the fine of 80 is "
        "withheld as stated, unchecked against the cap of four hours of base pay "
        "(art. 7 c. 4 L. 300/1970)"
    )
    assert effect.items == []
    assert effect.intents == []


def test_the_cap_is_four_hours() -> None:
    """The statutory number of hours."""
    assert Decimal(4) == CAP_HOURS


@pytest.mark.parametrize("amount", [Decimal(0), Decimal(-5)])
def test_a_fine_not_above_zero_is_rejected(amount: Decimal) -> None:
    """A fine of nothing or less is not a fine."""
    with pytest.raises(InvalidInputError) as raised:
        DisciplinaryFineEvent(_DAY, amount)
    assert raised.value.field == "DisciplinaryFineEvent.amount"
    assert raised.value.feature == _FEATURE


def test_a_fine_needs_a_date() -> None:
    """The day of the fine is a date."""
    with pytest.raises(InvalidInputError) as raised:
        DisciplinaryFineEvent(cast("date", "2026-01-15"), Decimal(5))
    assert raised.value.field == "DisciplinaryFineEvent.event_date"


def _decision(
    capability: str, reason: str, amount: Decimal | None
) -> CalculationDecision:
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule="r",
        rule_version="v",
        amount=amount,
    )


def test_fine_due_sums_the_fine_decisions_only() -> None:
    """Other capabilities, other reasons and no amount count nothing."""
    decisions = (
        _decision(_FEATURE, FINE_WITHHELD, Decimal("12.30")),
        _decision(_FEATURE, FINE_WITHHELD, Decimal("7.70")),
        _decision(_FEATURE, FINE_WITHHELD, None),
        _decision(_FEATURE, "other", Decimal(5)),
        _decision("board_price", FINE_WITHHELD, Decimal(9)),
    )

    assert fine_due(decisions) == Decimal(20)
    assert fine_due(()) == Decimal(0)


def test_no_net_left_withholds_nothing_and_reports_all() -> None:
    """A run with no net pay: no line, the whole fine reported."""
    ctx = cast("RunContext", SimpleNamespace())
    items, entries, issues = withhold_fine(ctx, (), Decimal("12.40"))

    assert (items, entries) == ((), ())
    (issue,) = issues
    assert issue.code == "disciplinary_fine_residual"
    assert issue.capability == _FEATURE
    assert issue.message == (
        "the net pay does not cover 12.40 of the fine: recover it outside the payroll"
    )


def test_each_withholding_sees_the_entries_of_the_earlier_ones() -> None:
    """The second withholding takes the net the first one leaves."""
    ctx = cast("RunContext", SimpleNamespace())
    first = cast("LedgerEntry", SimpleNamespace(name="first"))
    seen: list[tuple[object, ...]] = []

    def take_first(
        _ctx: RunContext, entries: tuple[LedgerEntry, ...], due: Decimal
    ) -> NetPostings:
        seen.append((entries, due))
        return (), (first,), ()

    def take_second(
        _ctx: RunContext, entries: tuple[LedgerEntry, ...], due: Decimal
    ) -> NetPostings:
        seen.append((entries, due))
        return (), (), ()

    base = cast("LedgerEntry", SimpleNamespace(name="base"))
    _, posted, _ = withhold_in_turn(
        ctx, (base,), ((take_first, Decimal(1)), (take_second, Decimal(2)))
    )

    assert posted == (first,)
    assert seen == [((base,), Decimal(1)), ((base, first), Decimal(2))]
