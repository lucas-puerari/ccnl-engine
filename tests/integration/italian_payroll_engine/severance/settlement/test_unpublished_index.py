"""A settlement whose month has no price index yet leaves the revaluation out."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.ledger.models import AccountKind
from tests.integration.italian_payroll_engine.severance.revaluation.test_services import (  # noqa: E501
    _with_december,
)
from tests.integration.italian_payroll_engine.severance.settlement.test_services_wiring import (  # noqa: E501
    _ledger,
    _run,
    _settlement,
)

_PENDING = "tfr_settlement_revaluation_pending"


def test_the_payout_waits_for_the_index_and_the_tax_does_not() -> None:
    """The TFR paid lacks the net revaluation alone; the tax is the same.

    The index of January is taken out of the data, so the test holds
    whatever months ISTAT has published.
    """
    published = _run()
    waiting = _run(repo=_with_december("103.7", months=0))
    due, tax = _settlement(published)
    due_waiting, tax_waiting = _settlement(waiting)
    revaluation = due.inputs["revaluation"]

    assert isinstance(revaluation, Decimal)
    assert revaluation > 0
    assert due.reason_code == "tfr_due"
    assert due_waiting.status is CalculationStatus.INCOMPLETE
    assert due_waiting.reason_code == "revaluation_pending"
    assert due_waiting.inputs["revaluation"] == "not_computed"
    assert due.amount is not None
    assert due_waiting.amount == due.amount - revaluation
    assert _ledger(waiting, AccountKind.TFR_SETTLEMENT) == due_waiting.amount
    assert (tax_waiting.status, tax_waiting.amount) == (tax.status, tax.amount)

    (issue,) = (i for i in waiting.issues if i.code == _PENDING)
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.capability == "termination_tfr"
    assert issue.cause is IssueCause.RULE
    assert _PENDING not in {i.code for i in published.issues}
