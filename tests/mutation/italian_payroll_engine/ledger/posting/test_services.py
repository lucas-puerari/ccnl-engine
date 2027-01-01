"""Ledger entries of posting intents: the note is kept, the entry ids are unique.

Each intent becomes one entry of the same competence period and payment date,
with the same entry id, account, amount and note.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.ledger.posting.services import post
from italian_payroll_engine.pay_item.facade import CompetencePeriod

_PERIOD = CompetencePeriod(year=2026, month=7)
_PAID = date(2026, 7, 31)


def _intent(entry_id: str, note: str = "") -> PostingIntent:
    return PostingIntent(
        entry_id=entry_id,
        source_item_id="item_1",
        pay_item_kind="bonus_earning",
        account=AccountKind.CASH_EARNINGS,
        amount=Decimal(100),
        note=note,
    )


def test_the_note_of_an_intent_is_kept_on_its_entry() -> None:
    """An intent noted 'arrears' keeps that note on the entry it becomes."""
    (entry,) = post((_intent("cash_1", note="arrears"),), _PERIOD, _PAID)

    assert entry.note == "arrears"
    assert (entry.entry_id, entry.amount, entry.account) == (
        "cash_1",
        Decimal(100),
        AccountKind.CASH_EARNINGS,
    )


def test_two_intents_with_one_entry_id_are_refused() -> None:
    """Entry ids must be unique in a batch: the second 'cash_1' is a duplicate."""
    with pytest.raises(
        ValueError, match="Duplicate entry_id in posting batch: 'cash_1'"
    ):
        post((_intent("cash_1"), _intent("cash_1")), _PERIOD, _PAID)


def test_distinct_entry_ids_are_posted_in_order() -> None:
    """Two intents with different ids become two entries in the same order."""
    entries = post((_intent("cash_1"), _intent("cash_2")), _PERIOD, _PAID)

    assert [entry.entry_id for entry in entries] == ["cash_1", "cash_2"]
