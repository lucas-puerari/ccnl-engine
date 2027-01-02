"""Posting notice pay, its contribution bases and its rule lineage."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.models import NoticeIndemnityItem
from italian_payroll_engine.pay_item.policies import (
    ContributionAxis,
    PolicyResolver,
    TfrAxis,
    _Rule,
)
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.termination.notice.posting.services import decided, post
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
    notice_terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect

_AMOUNT = Decimal(240)
_LIMITATIONS = ("notice_indemnity_tfr",)


def _notice_policy(contribution: ContributionAxis, tfr: TfrAxis) -> PolicyResolver:
    """Build a real resolver for the policy axes being tested.

    Returns:
        A resolver with one notice indemnity rule effective for the test period.
    """
    return PolicyResolver([
        _Rule(
            policy_id="test/notice",
            policy_version="1",
            kinds=("notice_indemnity_item",),
            effective_from=date(2026, 1, 1),
            effective_until=None,
            tax="separate",
            contribution=contribution,
            tfr=tfr,
            cost="employee_cash",
            legal_basis="Test policy",
        )
    ])


@pytest.mark.parametrize(
    ("contribution", "expected"),
    [
        (ContributionAxis.INCLUDED, Decimal(240)),
        (ContributionAxis.EXCLUDED, Decimal(0)),
    ],
)
def test_notice_inps_is_also_allocated_to_separate_tax(
    contribution: ContributionAxis, expected: Decimal
) -> None:
    """Only covered notice pay enters INPS, and all of it is taxed apart."""
    terms = notice_terms_of()
    ctx = replace(
        handler_context(terms), resolver=_notice_policy(contribution, TfrAxis.INCLUDED)
    )

    effect = post(_AMOUNT, terms, {}, ctx, (), tfr=True)

    assert effect.inps_delta == expected
    assert effect.apart_inps_delta == expected


@pytest.mark.parametrize(
    ("policy_tfr", "contract_tfr", "expected"),
    [
        (TfrAxis.INCLUDED, True, Decimal(180)),
        (TfrAxis.INCLUDED, False, Decimal(0)),
        (TfrAxis.EXCLUDED, True, Decimal(0)),
        (TfrAxis.EXCLUDED, False, Decimal(0)),
    ],
)
def test_notice_enters_tfr_only_with_policy_and_contract_inclusion(
    policy_tfr: TfrAxis, *, contract_tfr: bool, expected: Decimal
) -> None:
    """When both rules include it, only the eligible pay share enters TFR."""
    # Monthly pay with ratei is 1,200 * 13 / 12 = 1,300. The excluded
    # 325 is one quarter of it, so 240 - 60 = 180 enters TFR.
    terms = notice_terms_of(
        monthly=Decimal(1200), yearly_payments=Decimal(13), outside_tfr=Decimal(325)
    )
    ctx = replace(
        handler_context(terms),
        resolver=_notice_policy(ContributionAxis.INCLUDED, policy_tfr),
    )

    effect = post(_AMOUNT, terms, {}, ctx, (), tfr=contract_tfr)

    assert effect.tfr_delta == expected


@pytest.fixture
def notice_effect() -> EventEffect:
    """Post one notice indemnity under the bundled policy.

    Returns:
        The event effect for the March notice of 240 euros.
    """
    terms = notice_terms_of()
    ctx = handler_context(terms, paid_on=date(2026, 3, 27))
    return post(_AMOUNT, terms, {}, ctx, _LIMITATIONS, tfr=True)


def test_notice_pays_one_indemnity_item(notice_effect: EventEffect) -> None:
    """The notice is a single pay item for the event and payment period."""
    assert notice_effect.items == [
        NoticeIndemnityItem(
            item_id="notice-1",
            competence_period=CompetencePeriod(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            quantity=Decimal(1),
            amount=Decimal(240),
        )
    ]


def test_notice_posts_cash_earnings_under_the_resolved_policy(
    notice_effect: EventEffect,
) -> None:
    """The cash posting identifies the originating item and its policy."""
    assert notice_effect.intents == [
        PostingIntent(
            entry_id="notice_notice-1",
            source_item_id="notice-1",
            pay_item_kind="notice_indemnity_item",
            account=AccountKind.CASH_EARNINGS,
            amount=Decimal(240),
            policy_decision_id="it/earning/notice_indemnity",
        )
    ]


def test_notice_effect_retains_selected_limitations(notice_effect: EventEffect) -> None:
    """The posting preserves the limitation attached to the notice path."""
    assert notice_effect.limitations == _LIMITATIONS


def test_final_notice_decision_cites_the_clause() -> None:
    """The record of the final decision retains the clause used."""
    clause = SourceLocation(
        source_document=SourceDocument(
            document_id="notice-terms",
            title="Test notice terms",
            kind=SourceKind.ASSOCIAZIONE,
            url="https://example.org/notice-terms.pdf",
            sha256="0" * 64,
        ),
        section="Art. 8",
    )
    terms = notice_terms_of(source=clause)

    decision = decided(terms, "notice_indemnity_due", _AMOUNT, {})

    assert decision.status is CalculationStatus.FINAL
    assert decision.source == clause
