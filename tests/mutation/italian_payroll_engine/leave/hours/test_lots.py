"""Ordered ferie portions in a leave balance."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.balance.persistence.migration.services import (
    STATE_MIGRATIONS,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.hours.rules import (
    HoursLots,
    check_hours_lots,
    credited_hours,
    hours_lots,
    split_hours,
)
from italian_payroll_engine.leave.types import LeaveBucket

_D = Decimal
_HALF = _D("0.5")
_FULL = _D(1)
_BALANCE = LeaveBalance(LeaveBucket.FERIE, 2026, _D(24), _D(0))


def test_legacy_and_imported_portions() -> None:
    """An omitted ratio uses current pay; a legacy weight is an average."""
    assert hours_lots(replace(_BALANCE, settled=True)) == ()
    assert hours_lots(_BALANCE) == ((_D(24), None),)
    assert hours_lots(replace(_BALANCE, hours_twelfths=_D(12))) == ((_D(24), _HALF),)
    partial = replace(_BALANCE, hours_lots=((_D(12), _FULL),))
    assert hours_lots(partial) == ((_D(12), _FULL), (_D(12), None))
    labelled = replace(_BALANCE, hours_lots=((_D(24), _FULL),))
    assert hours_lots(labelled) == labelled.hours_lots
    check_hours_lots(labelled)


@pytest.mark.parametrize(
    "lots",
    [((_D(25), _FULL),), ((_D(12), _D(2)),), ((_D(12), _D(0)),), ((_D(0), _FULL),)],
)
def test_invalid_opening_portions(lots: HoursLots) -> None:
    """The input cannot assign more than the residual, or a nonphysical ratio."""
    with pytest.raises(InvalidInputError) as error:
        replace(_BALANCE, hours_lots=lots)
    assert error.value.field == "LeaveBalance.hours_lots"
    assert error.value.feature == "leave"


def test_credits_only_preserve_the_unspent_days() -> None:
    """A credit covers advances first; a reversal removes the newest days."""
    held = replace(_BALANCE, hours_lots=((_D(12), _FULL), (_D(12), _HALF)))
    assert credited_hours(held, _D(12), None) == held.hours_lots
    assert credited_hours(held, _D(-12), _HALF) == ((_D(12), _FULL),)
    assert credited_hours(_BALANCE, _D(12), _HALF) == ((_D(24), None), (_D(12), _HALF))
    advance = replace(_BALANCE, taken_twelfths=_D(36))
    assert credited_hours(advance, _D(12), _HALF) == ()
    assert credited_hours(advance, _D(24), _HALF) == ((_D(12), _HALF),)


def test_fractional_credits_do_not_create_impossible_ratios_or_unknown_dust() -> None:
    """A 14.333 credit can pick up dust when added to a legacy weight."""
    credit = _D("14.333")
    held = replace(
        _BALANCE, accrued_twelfths=credit, hours_twelfths=credit + _D("1e-25")
    )
    account = LeaveAccount((held,)).credited(
        held.bucket, held.year, credit, exact=True, ferie_ratio=_FULL
    )
    assert account.balance(held.bucket, held.year).hours_lots == ((2 * credit, _FULL),)
    labelled = replace(held, hours_lots=((credit - _D("1e-25"), _FULL),))
    assert hours_lots(labelled) == labelled.hours_lots


def test_fifo_split_takes_an_old_portion_and_part_of_the_next() -> None:
    """Advances below zero are not added to the lots."""
    lots = ((_D(12), _FULL), (_D(12), _HALF), (_D(6), None))
    assert split_hours(lots, _D(18)) == (
        ((_D(12), _FULL), (_D(6), _HALF)),
        ((_D(6), _HALF), (_D(6), None)),
    )
    assert split_hours(lots, _D(36)) == (lots, ())


def test_a_schema_31_balance_retains_its_legacy_weight() -> None:
    """The migration preserves its only known working-time information."""
    fields: dict[str, Any] = {"hours_twelfths": {"$decimal": "12"}}
    leave = {"fields": {"balances": {"$tuple": [{"fields": fields}]}}}
    tree = {"fields": {"accrual": {"fields": {"leave": leave}}}}
    migrated: Any = STATE_MIGRATIONS[31](tree)
    balances = migrated["fields"]["accrual"]["fields"]["leave"]["fields"]["balances"]
    assert balances["$tuple"][0]["fields"] == {
        "hours_twelfths": {"$decimal": "12"},
        "hours_lots": None,
        "hours_changed": False,
    }
    assert "hours_lots" not in fields


_DUST = _D("1e-20")


def test_portions_over_the_residual_by_the_tolerance_are_accepted() -> None:
    """The excess must be above 1e-20 days to be rejected."""
    over = replace(_BALANCE, hours_lots=((_D(24) + _DUST, _FULL),))
    assert over.hours_lots == ((_D(24) + _DUST, _FULL),)


def test_two_portions_are_added_up_against_the_residual() -> None:
    """13 and 12 days are more than the 24 left, though neither is alone."""
    with pytest.raises(InvalidInputError):
        replace(_BALANCE, hours_lots=((_D(13), _FULL), (_D(12), _HALF)))


def test_a_remainder_of_the_tolerance_is_not_a_portion() -> None:
    """Only more than 1e-20 days left unlabelled make a portion of their own."""
    short = replace(_BALANCE, hours_lots=((_D(24) - _DUST, _FULL),))
    assert hours_lots(short) == short.hours_lots


def test_a_credit_of_nothing_leaves_the_portions_as_they_are() -> None:
    """Even those over the residual by the tolerance: nothing is reversed."""
    over = replace(_BALANCE, hours_lots=((_D(24) + _DUST, _FULL),))
    assert credited_hours(over, _D(0), _HALF) == over.hours_lots


def test_less_than_a_day_left_is_still_a_portion() -> None:
    """Half a day unspent keeps its place, at an unknown ratio."""
    half_day = replace(_BALANCE, taken_twelfths=_D("23.5"))
    assert hours_lots(half_day) == ((_HALF, None),)


def test_a_credit_below_one_is_added_at_the_ratio_of_its_month() -> None:
    """Half a day credited to 24 unlabelled ones is a second portion."""
    assert credited_hours(_BALANCE, _HALF, _FULL) == ((_D(24), None), (_HALF, _FULL))


def test_a_credit_at_the_last_ratio_grows_only_the_last_portion() -> None:
    """The 12 full-time days stay apart from the 12 + 2 at half time."""
    held = replace(_BALANCE, hours_lots=((_D(12), _FULL), (_D(12), _HALF)))
    assert credited_hours(held, _D(2), _HALF) == ((_D(12), _FULL), (_D(14), _HALF))
