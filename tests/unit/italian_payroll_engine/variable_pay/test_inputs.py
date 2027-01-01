"""Checks for rejected renewal dates on non-renewal bonuses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.inputs import BonusEvent


def test_nonrenewal_signing_date_reports_rejected_field() -> None:
    """The error identifies the date rather than rejecting the whole input."""
    with pytest.raises(InvalidInputError) as caught:
        BonusEvent(date(2026, 3, 10), Decimal(25), agreement_signed_on=date(2026, 1, 1))
    assert caught.value.field == "BonusEvent.agreement_signed_on"


def test_nonrenewal_signing_date_reports_bonus_feature() -> None:
    """The structured error identifies the bonus feature."""
    with pytest.raises(InvalidInputError) as caught:
        BonusEvent(date(2026, 3, 10), Decimal(25), agreement_signed_on=date(2026, 1, 1))
    assert caught.value.feature == "bonus"


def test_nonrenewal_signing_date_explains_the_rule() -> None:
    """The diagnostic explains why a signing date is not accepted."""
    with pytest.raises(InvalidInputError) as caught:
        BonusEvent(date(2026, 3, 10), Decimal(25), agreement_signed_on=date(2026, 1, 1))
    assert caught.value.args[0] == (
        "BonusEvent.agreement_signed_on applies only to "
        "kind='contract_renewal'; got kind='bonus'"
    )
