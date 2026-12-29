"""The account of the banked overtime hours and its deadline."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.leave.bank.models import OvertimeBank
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.event_kinds import OvertimeKind

_CLAUSE = RuleProvenance(status=ProvenanceStatus.ASSUMED)


def test_an_own_account_ends_in_december_of_its_year() -> None:
    """December of the same year, at the hourly quota, with no choice left."""
    deadline = OvertimeBank(bucket=LeaveBucket.BANCA_ORE, year_end=_CLAUSE).deadline
    assert deadline is not None
    assert (deadline.carry_until_month, deadline.carry_years) == (12, 0)
    assert (deadline.carry_fixed, deadline.permits_hourly) == (True, True)
    assert deadline.buckets == (LeaveBucket.BANCA_ORE,)
    assert deadline.provenance == _CLAUSE


def test_a_permit_bucket_keeps_the_deadline_of_its_permits() -> None:
    """The bank kept with the PAR has no deadline of its own."""
    assert OvertimeBank(bucket=LeaveBucket.ROL).deadline is None


@pytest.mark.parametrize(
    ("bucket", "clause"),
    [(LeaveBucket.ROL, _CLAUSE), (LeaveBucket.BANCA_ORE, None)],
)
def test_the_clause_goes_with_the_own_account(
    bucket: LeaveBucket, clause: RuleProvenance | None
) -> None:
    """A year-end clause on permits, or an own account without one, is refused."""
    with pytest.raises(ValidationError, match="year_end goes with the banca_ore"):
        OvertimeBank(bucket=bucket, year_end=clause)


def test_the_hours_carried_into_the_next_year() -> None:
    """May of the next year, at the pay of 31 December."""
    bank = OvertimeBank(
        bucket=LeaveBucket.BANCA_ORE,
        year_end=_CLAUSE,
        pay_month=5,
        carry_years=1,
        year_end_pay=True,
    )
    assert bank.deadline is not None
    assert (bank.deadline.carry_until_month, bank.deadline.carry_years) == (5, 1)


def test_the_pay_of_december_is_of_hours_carried() -> None:
    """Hours paid within their year have no 31 December behind them."""
    with pytest.raises(ValidationError, match="hours carried into the next year"):
        OvertimeBank(bucket=LeaveBucket.BANCA_ORE, year_end=_CLAUSE, year_end_pay=True)


def test_a_banked_hour_is_never_less_than_an_hour() -> None:
    """One hour or more; a smaller share is refused."""
    whole = OvertimeBank.model_validate({
        "bucket": LeaveBucket.ROL,
        "hours_credited": {OvertimeKind.WEEKDAY: 1},
    })

    assert whole.hours_credited == {OvertimeKind.WEEKDAY: Decimal(1)}
    assert OvertimeBank(bucket=LeaveBucket.ROL).hours_credited == {}
    with pytest.raises(ValidationError, match="hours_credited"):
        OvertimeBank.model_validate({
            "bucket": LeaveBucket.ROL,
            "hours_credited": {OvertimeKind.WEEKDAY: "0.99"},
        })
