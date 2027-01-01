"""The TFR rate the notice indemnity is taxed at (art. 19 c. 2 TUIR).

A Turismo level 4 run of November 2026.  An indemnity of 1,000 less 94.90 of
employee INPS leaves 905.10 taxable: at 23%, 208.17.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import SEVERANCE_WITHHOLDING
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.models import NoticeIndemnityItem
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.settlement.services import (
    RATE_UNKNOWN,
    notice_tax,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ITEM = NoticeIndemnityItem(
    item_id="notice-1",
    competence_period=CompetencePeriod(year=2026, month=11),
    payment_date=date(2026, 11, 27),
    quantity=Decimal(1),
    amount=Decimal(1000),
)
_INPS = Decimal("94.90")


def _context(*events: TerminationTFREvent) -> RunContext:
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=11),
        payment_date=date(2026, 11, 27),
        ccnl_id="turismo-federalberghi",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=11, year=2026),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 11, 30)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    return replace(ctx, request=replace(ctx.request, events=events))


def _stated(rate: str) -> TerminationTFREvent:
    return TerminationTFREvent(
        date(2026, 11, 30), amount=Decimal(5000), separate_tax_rate=Decimal(rate)
    )


@pytest.mark.parametrize(
    ("settled", "events", "rate", "tax"),
    [
        (None, (_stated("0.23"),), "0.23", "208.17"),
        # The settlement the run computes wins over the stated one.
        (Decimal("0.27"), (_stated("0.23"),), "0.27", "244.38"),
    ],
    ids=["stated", "settled"],
)
def test_the_indemnity_is_taxed_at_the_rate_of_the_tfr(
    settled: Decimal | None,
    events: tuple[TerminationTFREvent, ...],
    rate: str,
    tax: str,
) -> None:
    """One separate-tax entry on the indemnity, and its decision."""
    ctx = _context(*events)

    result = notice_tax(ctx, (_ITEM,), _INPS, settled)

    (entry,) = result.entries
    assert (entry.account, entry.amount, entry.source_item_id) == (
        AccountKind.SEPARATE_TAX,
        Decimal(tax),
        "notice-1",
    )
    assert entry.policy_decision_id
    (decision,) = result.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "taxed_at_tfr_rate",
        Decimal(tax),
    )
    assert (decision.rule, decision.rule_version) == ("tax/separate:art19c2", "2026")
    assert decision.inputs["rate"] == Decimal(rate)
    assert decision.inputs["taxable"] == Decimal("905.10")
    assert result.issues == ()


@pytest.mark.parametrize(
    "events",
    [(), (TerminationTFREvent(date(2026, 11, 30)),)],
    ids=["no_settlement", "computed_without_a_rate"],
)
def test_without_a_tfr_rate_nothing_is_withheld(
    events: tuple[TerminationTFREvent, ...],
) -> None:
    """The run says so and leaves the tax incomplete."""
    result = notice_tax(_context(*events), (_ITEM,), _INPS, None)

    assert result.entries == ()
    (decision,) = result.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.INCOMPLETE,
        RATE_UNKNOWN,
        None,
    )
    assert [(i.code, i.blocks) for i in result.issues] == [(RATE_UNKNOWN, True)]


def test_only_the_tfr_event_states_the_rate() -> None:
    """The notice event before it is skipped: 905.10 at 23% is 208.17.

    The entry is remitted with the code of the severance withholding.
    """
    ctx = _context()
    events = (NoticeIndemnityEvent(date(2026, 11, 30)), _stated("0.23"))
    ctx = replace(ctx, request=replace(ctx.request, events=events))

    (entry,) = notice_tax(ctx, (_ITEM,), _INPS, None).entries

    assert (entry.amount, entry.remittance_code) == (
        Decimal("208.17"),
        SEVERANCE_WITHHOLDING,
    )


def test_the_missing_rate_is_reported_on_the_notice() -> None:
    """The issue and the decision belong to the notice and say what to pass."""
    result = notice_tax(_context(), (_ITEM,), _INPS, None)

    (issue,) = result.issues
    assert (issue.capability, issue.status) == (
        "termination_notice",
        CalculationStatus.INCOMPLETE,
    )
    assert issue.message == (
        "the notice indemnity is taxed at the rate of the TFR of the "
        "termination (art. 19 c. 2 TUIR), which the run does not settle: pass "
        "a TerminationTFREvent; no tax is withheld on it"
    )
    assert result.decisions[0].capability == "termination_notice"
