"""The interest posted on a TFR paid past the term of the CCNL.

Commercio art. 255: 45 days, then the official rate plus 2 points.  Out on 31
March 2026 the term is 15 May; 10,000 paid on 14 June is 30 days late.  At an
official rate of 1.5%: 10,000 x 3.5% x 30 / 365 = 28.77, taxed at the 23% of
the TFR, 6.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import SEVERANCE_WITHHOLDING
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.models import TfrSettlementItem
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.severance.settlement.interest.services import (
    LateInterest,
    late_interest,
)

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

_COMMERCIO = "commercio-confcommercio"
_ENDED = date(2026, 3, 31)
_PAID = date(2026, 6, 14)


def _tfr(amount: str) -> PayItem:
    return TfrSettlementItem(
        item_id="tfr",
        competence_period=CompetencePeriod(year=2026, month=6),
        payment_date=_PAID,
        quantity=Decimal(1),
        amount=Decimal(amount),
    )


def _event(
    official: str | None = "0.015", stated_rate: str | None = None
) -> TerminationTFREvent:
    return TerminationTFREvent(
        _ENDED,
        official_rate=None if official is None else Decimal(official),
        amount=None if stated_rate is None else Decimal(10000),
        separate_tax_rate=None if stated_rate is None else Decimal(stated_rate),
    )


def _interest(
    events: tuple[TerminationTFREvent, ...],
    *,
    ccnl_id: str = _COMMERCIO,
    paid_on: date = _PAID,
    paid: str | None = "10000",
    tax_rate: str | None = "0.23",
    changes: dict[str, object] | None = None,
) -> LateInterest:
    ccnl = load_ccnl(ccnl_id).model_copy(update=changes or {})
    ctx = SimpleNamespace(
        request=SimpleNamespace(events=events),
        contract=SimpleNamespace(ccnl=ccnl, tctx=SimpleNamespace(payment=paid_on)),
        cp=CompetencePeriod(year=paid_on.year, month=paid_on.month),
        resolver=bundled_policies(),
        policy_context=PolicyContext(year=2026, as_of=paid_on),
        run_id="june",
        fiscal_year=2026,
    )
    return late_interest(
        cast("RunContext", ctx),
        () if paid is None else (_tfr(paid),),
        None if tax_rate is None else Decimal(tax_rate),
    )


def test_the_interest_is_posted_with_the_tax_of_the_tfr() -> None:
    """One settlement item, its two entries and the decision."""
    result = _interest((_event(),))

    (item,) = result.items
    assert (item.item_id, item.amount) == ("tfr_interest_june", Decimal("28.77"))
    interest, tax = result.entries
    assert (interest.account, interest.amount, interest.remittance_code) == (
        AccountKind.TFR_SETTLEMENT,
        Decimal("28.77"),
        None,
    )
    assert (tax.account, tax.amount, tax.remittance_code) == (
        AccountKind.SEPARATE_TAX,
        Decimal("6.62"),
        SEVERANCE_WITHHOLDING,
    )
    assert interest.policy_decision_id
    assert interest.policy_decision_id == tax.policy_decision_id
    (decision,) = result.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "late_interest",
        Decimal("28.77"),
    )
    assert decision.rule == f"ccnl/{_COMMERCIO}:work_rules.late_tfr_interest"
    assert decision.inputs == {
        "tfr_paid": Decimal(10000),
        "term": "2026-05-15",
        "days_late": "30",
        "official_rate": Decimal("0.015"),
        "interest_rate": Decimal("0.035"),
        "separate_tax": Decimal("6.62"),
    }
    assert result.issues == ()


def test_a_stated_rate_taxes_the_interest_without_a_computed_settlement() -> None:
    """The rate of the stated payout, 27%: 28.77 x 0.27 = 7.77."""
    result = _interest((_event(stated_rate="0.27"),), tax_rate=None)

    assert [e.amount for e in result.entries] == [
        Decimal("28.77"),
        Decimal("7.77"),
    ]


def test_without_a_tfr_rate_the_interest_is_not_taxed() -> None:
    """One entry, and the decision says the tax is not computed."""
    result = _interest((_event(),), tax_rate=None)

    assert [e.account for e in result.entries] == [AccountKind.TFR_SETTLEMENT]
    assert result.decisions[0].inputs["separate_tax"] == "not_computed"


def test_the_legal_interest_runs_from_the_end_of_the_employment() -> None:
    """UNEBA art. 76: 4,500 x 1.6% x 92 / 365 = 18.15 on 1 July."""
    result = _interest(
        (_event("0.016"),),
        ccnl_id="uneba-uneba",
        paid_on=date(2026, 7, 1),
        paid="4500",
    )

    (decision,) = result.decisions
    assert decision.amount == Decimal("18.15")
    assert (decision.inputs["term"], decision.inputs["days_late"]) == (
        "2026-06-30",
        "92",
    )


@pytest.mark.parametrize(
    ("events", "paid_on", "paid", "ccnl_id"),
    [
        ((), _PAID, "10000", _COMMERCIO),
        ((_event(),), date(2026, 5, 15), "10000", _COMMERCIO),
        ((_event(),), _PAID, None, _COMMERCIO),
        ((_event(None),), _PAID, "10000", "metalmeccanico-federmeccanica"),
    ],
    ids=["no_termination", "on_the_last_day", "nothing_paid", "no_clause"],
)
def test_nothing_is_owed_without_a_late_payment(
    events: tuple[TerminationTFREvent, ...],
    paid_on: date,
    paid: str | None,
    ccnl_id: str,
) -> None:
    """No item, decision or notice."""
    found = _interest(events, paid_on=paid_on, paid=paid, ccnl_id=ccnl_id)

    assert found == LateInterest()


@pytest.mark.parametrize(
    ("ccnl_id", "paid_on", "days", "owed"),
    [
        (
            _COMMERCIO,
            date(2026, 5, 16),
            1,
            "an interest at the official rate plus 2.00 points",
        ),
        (
            "uneba-uneba",
            date(2026, 7, 1),
            1,
            "the legal interest from the end of the employment",
        ),
    ],
)
def test_an_unstated_rate_is_asked_and_nothing_is_posted(
    ccnl_id: str, paid_on: date, days: int, owed: str
) -> None:
    """A notice that does not block, naming what the CCNL owes."""
    result = _interest((_event(None),), ccnl_id=ccnl_id, paid_on=paid_on)

    assert result.items == ()
    assert result.entries == ()
    (issue,) = result.issues
    assert (issue.code, issue.fact, issue.status, issue.blocks) == (
        "tfr_late_interest_rate_unstated",
        "official_rate",
        CalculationStatus.PROVISIONAL,
        False,
    )
    assert f"paid {days} days past its term" in issue.message
    assert owed in issue.message


def test_a_rate_is_refused_where_the_ccnl_sets_no_interest() -> None:
    """The field has no use there."""
    with pytest.raises(InvalidInputError, match="sets no interest") as refused:
        _interest((_event(),), ccnl_id="metalmeccanico-federmeccanica")

    assert refused.value.field == "TerminationTFREvent.official_rate"


def test_the_entries_and_the_item_carry_their_own_identity() -> None:
    """One interest: quantity 1; the tax entry adds ``_tax`` to the id."""
    result = _interest((_event(),))

    (item,) = result.items
    assert item.quantity == 1
    assert [e.entry_id for e in result.entries] == [
        "tfr_interest_june",
        "tfr_interest_june_tax",
    ]
    work = load_ccnl(_COMMERCIO).work_rules
    assert work is not None
    assert work.late_tfr_interest is not None
    (decision,) = result.decisions
    assert decision.capability == "termination_tfr"
    assert decision.source is not None
    assert decision.source == work.late_tfr_interest.provenance.location


def test_the_decision_takes_the_version_of_the_ruleset() -> None:
    """The ruleset's own version, or the fiscal year without a ruleset."""
    ruleset = load_ccnl(_COMMERCIO).ruleset
    assert ruleset is not None
    versioned = ruleset.model_copy(update={"version": "7.0"})

    stated = _interest((_event(),), changes={"ruleset": versioned})
    unstated = _interest((_event(),), changes={"ruleset": None})

    assert stated.decisions[0].rule_version == "7.0"
    assert unstated.decisions[0].rule_version == "2026"


def test_a_ccnl_without_work_rules_owes_nothing() -> None:
    """No clause to apply, and no rate given."""
    found = _interest((_event(None),), changes={"work_rules": None})

    assert found == LateInterest()


def test_the_refusal_and_the_notice_say_what_they_concern() -> None:
    """Both belong to the TFR of the termination, and the notice names the term.

    45 days from 31 March 2026 end on 15 May: on 17 May the TFR is 2 days late.
    """
    with pytest.raises(InvalidInputError) as refused:
        _interest((_event(),), ccnl_id="metalmeccanico-federmeccanica")
    (issue,) = _interest((_event(None),), paid_on=date(2026, 5, 17)).issues

    assert str(refused.value) == "the CCNL sets no interest on a TFR paid late"
    assert refused.value.feature == "termination_tfr"
    assert issue.capability == "termination_tfr"
    assert issue.message == (
        "the TFR is paid 2 days past its term of 2026-05-15: when the delay is "
        "not of the worker the CCNL owes an interest at the official rate plus "
        "2.00 points; state TerminationTFREvent.official_rate, none is posted"
    )


def test_the_legal_interest_notice_names_its_start() -> None:
    """UNEBA owes it from the end of the employment."""
    (issue,) = _interest(
        (_event(None),), ccnl_id="uneba-uneba", paid_on=date(2026, 7, 1)
    ).issues

    assert (
        "the CCNL owes the legal interest from the end of the employment; state"
        in issue.message
    )
