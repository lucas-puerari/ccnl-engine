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

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.ledger.models import AccountKind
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
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.personal_withholding.net.services import NetPostings

pytestmark = pytest.mark.legal_scenario

_DAY = date(2026, 1, 15)
_FEATURE = "disciplinary_fine"
_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    seniority=new_hire(),
    contract_type=Permanent(),
)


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


def _run(*events: DisciplinaryFineEvent) -> PeriodResult:
    return regular_period(employment=_EMPLOYMENT, events=events)


def _withheld(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.PERSONAL_WITHHOLDINGS
            and e.source_item_id.startswith("disciplinary_fine_")
        ),
        Decimal(0),
    )


def _decisions(result: PeriodResult) -> list[CalculationDecision]:
    return [d for d in result.decisions if d.capability == _FEATURE]


@pytest.mark.census("commercio-confcommercio")
def test_the_fine_comes_off_the_net_only() -> None:
    """20.00 off the net; gross, taxes, contributions and cost unchanged."""
    plain = _run()
    fined = _run(DisciplinaryFineEvent(_DAY, Decimal(20)))

    assert _withheld(fined) == Decimal(20)
    assert fined.period_net == plain.period_net - Decimal(20)
    assert fined.period_gross == plain.period_gross
    assert fined.period_employer_cost == plain.period_employer_cost
    assert fined.tax_computation == plain.tax_computation
    assert fined.contribution_breakdown == plain.contribution_breakdown
    (decision,) = _decisions(fined)
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == FINE_WITHHELD
    assert decision.rule == "ccnl/commercio-confcommercio:disciplinary_fine"
    assert decision.amount == Decimal(20)
    assert decision.inputs == {
        "fine": Decimal(20),
        "withheld": Decimal(20),
        "cap_hours": Decimal(4),
        "cap": Decimal("42.47"),
    }
    assert not [i for i in fined.issues if i.capability == _FEATURE]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("fine", "withheld", "notice"),
    [
        (Decimal("42.47"), Decimal("42.47"), False),
        (Decimal("42.48"), Decimal("42.47"), True),
        (Decimal(100), Decimal("42.47"), True),
    ],
    ids=["at_the_cap", "a_cent_above", "far_above"],
)
def test_four_hours_of_pay_cap_the_fine(
    fine: Decimal, withheld: Decimal, notice: bool
) -> None:
    """At the cap the whole fine; above it the cap, and a notice of the rest."""
    result = _run(DisciplinaryFineEvent(_DAY, fine))

    assert _withheld(result) == withheld
    (decision,) = _decisions(result)
    assert decision.amount == withheld
    issues = [i for i in result.issues if i.code == "disciplinary_fine_above_cap"]
    assert len(issues) == int(notice)
    for issue in issues:
        assert issue.capability == _FEATURE
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.cause is IssueCause.CONDITION
        assert issue.blocks is False
        assert issue.message == (
            f"the fine of {fine} exceeds four hours of base pay, 42.47 "
            f"(art. 7 c. 4 L. 300/1970): 42.47 is withheld and {fine - withheld} "
            "is not"
        )


def test_two_fines_of_a_month_add_up() -> None:
    """10.00 and 15.50, each under the cap: 25.50 off the net."""
    result = _run(
        DisciplinaryFineEvent(_DAY, Decimal(10)),
        DisciplinaryFineEvent(date(2026, 1, 20), Decimal("15.50")),
    )

    assert _withheld(result) == Decimal("25.50")
    assert [d.amount for d in _decisions(result)] == [Decimal(10), Decimal("15.50")]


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
