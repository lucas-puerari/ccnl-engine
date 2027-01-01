"""The notice of an entry pay whose clause is not stated."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.apprenticeship.models import UnderClassificationPeriod
from italian_payroll_engine.compensation.entry.models import EntryPay
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.entry_clause.rules import entry_clause_issue
from italian_payroll_engine.inputs import FixedTerm, Permanent

if TYPE_CHECKING:
    from italian_payroll_engine.employment.contract.types import Contract
    from italian_payroll_engine.period.context.services import RunContext

_PERIODS = (UnderClassificationPeriod(months_from=0, months_until=12, levels_below=1),)
_ONE = EntryPay(periods=_PERIODS, clause="general")
_BOTH = EntryPay(
    periods=_PERIODS,
    clause="general",
    alternative=EntryPay(periods=_PERIODS, clause="craft"),
)


def _ctx(contract: Contract, rule: EntryPay | None) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(contract_type=contract),
            contract=SimpleNamespace(ccnl=SimpleNamespace(entry_pay=rule)),
        ),
    )


def test_the_notice_names_both_clauses() -> None:
    """It does not block, and names the input."""
    issue = entry_clause_issue(_ctx(Permanent(entry_pay=True), _BOTH))

    assert issue is not None
    assert issue.code == "entry_pay_clause_unstated"
    assert issue.capability == "base_salary"
    assert issue.message == (
        "the CCNL has two entry pay clauses for this worker: general is paid, "
        "craft pays other shares; state Permanent.entry_pay_clause"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "entry_pay_clause"
    assert issue.blocks is False


@pytest.mark.parametrize(
    ("contract", "rule"),
    [
        (Permanent(entry_pay=True), None),
        (Permanent(entry_pay=True), _ONE),
        (Permanent(), _BOTH),
        (Permanent(entry_pay=True, entry_pay_clause="craft"), _BOTH),
        (FixedTerm(renewals=0), _BOTH),
    ],
    ids=["no_rule", "one_clause", "no_entry_pay", "named", "fixed_term"],
)
def test_nothing_to_ask(contract: Contract, rule: EntryPay | None) -> None:
    """One clause, or a clause named, leaves nothing open."""
    assert entry_clause_issue(_ctx(contract, rule)) is None
