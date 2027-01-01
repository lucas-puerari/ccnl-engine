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
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.personal_withholding.fine.handlers import (
    FINE_WITHHELD,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.legal_scenario

_DAY = date(2026, 1, 15)
_FEATURE = "disciplinary_fine"
_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    seniority=new_hire(),
    contract_type=Permanent(),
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
