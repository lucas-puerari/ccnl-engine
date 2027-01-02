"""Sunday holiday posting preserves tax treatment and the quota's audit trail."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.sunday_holiday.posting.services import (
    SundayHoliday,
    decision,
    posted,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_NOTICE = CalculationIssue(
    code="sunday_holiday_quota_unresolved",
    message="One of the holiday quotas could not be determined.",
    status=CalculationStatus.FINAL,
    capability="sunday_holiday",
    cause=IssueCause.CONDITION,
    blocks=False,
)


@pytest.fixture
def context() -> RunContext:
    """Build the April 2027 context without calculating the payslip.

    Returns:
        The run context with the bundled rules and policies.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2027, 4),
        payment_date=date(2027, 4, 27),
        ccnl_id="bcc-credito-cooperativo",
        level_code="3AP1",
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.fixture
def totals() -> _EventTotals:
    """Start with distinct event bases and an existing limitation.

    Returns:
        The event totals before any holiday quota is added.
    """
    return _EventTotals(
        inps_base=Decimal(10),
        tfr_base=Decimal(20),
        irpef_base=Decimal(30),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
        limitations=frozenset({"other"}),
    )


def test_posted_quota_retains_source_and_ordinary_earning_policy(
    context: RunContext,
) -> None:
    """A fixed allowance is a cash earning included in INPS, TFR and IRPEF."""
    source = "L. 260/1949 art. 5"
    quota = posted(context, ("holiday", Decimal(1), Decimal(3), source), "law", {})

    (item,) = quota.items
    (entry,) = quota.entries
    assert item.source == source
    assert entry.pay_item_id == item.item_id
    assert entry.account == AccountKind.CASH_EARNINGS
    assert entry.amount == Decimal(3)
    assert entry.policy_decision_id == "it/earning/ordinary"
    assert quota.taxed == (True, True, True)


def test_quota_decision_is_final(context: RunContext) -> None:
    """A resolved holiday quota records a final decision."""
    recorded = decision(context, "law", {"days": "2027-04-25"}, Decimal(3))

    assert recorded.status is CalculationStatus.FINAL


@pytest.mark.parametrize("paid_first", [True, False])
def test_combined_treatment_comes_from_the_quota_that_pays(
    context: RunContext, *, paid_first: bool
) -> None:
    """An empty quota must not override the paid quota's ordinary treatment."""
    paid = posted(context, ("holiday", Decimal(1), Decimal(3), "law"), "law", {})
    empty = SundayHoliday()

    combined = paid.plus(empty) if paid_first else empty.plus(paid)

    assert combined.taxed == (True, True, True)


@pytest.mark.parametrize(("in_base", "tfr"), [(True, "26.75"), (False, "20")])
def test_the_part_out_of_the_tfr_of_two_quotas(
    totals: _EventTotals, *, in_base: bool, tfr: str
) -> None:
    """3 + 4 less 0.10 and 0.15, in the TFR base alone, when the item is in it."""
    taxed = (True, in_base, True)
    one = SundayHoliday(amount=Decimal(3), taxed=taxed, outside_tfr=Decimal("0.10"))
    two = SundayHoliday(amount=Decimal(4), taxed=taxed, outside_tfr=Decimal("0.15"))
    added = one.plus(two).added_to(totals)

    assert (added.inps_base, added.irpef_base) == (Decimal(17), Decimal(37))
    assert added.tfr_base == Decimal(tfr)


def test_combining_quotas_preserves_both_posting_trails(context: RunContext) -> None:
    """Both sets of audit records survive in the order of the quotas."""
    first = posted(context, ("holiday", Decimal(1), Decimal(3), "law"), "law", {})
    second = posted(context, ("further", Decimal(1), Decimal(4), "ccnl"), "ccnl", {})
    first = replace(first, issues=(_NOTICE,))
    second_notice = replace(
        _NOTICE, code="ex_november_fourth_full_quota", message="The full quota is paid."
    )
    second = replace(second, issues=(second_notice,))
    (first_item,), (second_item,) = first.items, second.items
    (first_entry,), (second_entry,) = first.entries, second.entries
    (first_decision,), (second_decision,) = first.decisions, second.decisions

    combined = first.plus(second)

    assert combined.items == (first_item, second_item)
    assert combined.entries == (first_entry, second_entry)
    assert combined.decisions == (first_decision, second_decision)
    assert combined.issues == (_NOTICE, second_notice)


@pytest.mark.parametrize(
    ("taxed", "bases"),
    [
        ((True, True, True), (3, 3, 3)),
        ((True, False, True), (3, 0, 3)),
        ((False, True, False), (0, 3, 0)),
    ],
)
def test_the_quota_adds_to_the_bases_it_is_taxed_in(
    totals: _EventTotals, taxed: tuple[bool, bool, bool], bases: tuple[int, int, int]
) -> None:
    """The quota enters the INPS, TFR and IRPEF bases its treatment names."""
    added = SundayHoliday(amount=Decimal(3), taxed=taxed).added_to(totals)

    assert [added.inps_base, added.tfr_base, added.irpef_base] == [
        Decimal(10 + bases[0]),
        Decimal(20 + bases[1]),
        Decimal(30 + bases[2]),
    ]


def test_adding_a_quota_to_event_totals_preserves_audit_records(
    context: RunContext, totals: _EventTotals
) -> None:
    """Append the quota's decision and notice without erasing prior records."""
    prior = decision(context, "permit", {"days": "2027-04-25"}, Decimal(0))
    totals = replace(totals, decisions=(prior,))
    resolved = posted(context, ("further", Decimal(1), Decimal(3), "ccnl"), "ccnl", {})
    quota = replace(resolved, issues=(_NOTICE,))
    (recorded,) = quota.decisions

    added = quota.added_to(totals)

    assert added.decisions == (prior, recorded)
    assert added.issues == (_NOTICE,)
    assert added.limitations == {"other"}
