"""The base of the gratifica feriale and the validation of its clause."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from ccnl_engine.compensation.allowance.models import Allowance
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.compensation.holiday_bonus.models import HolidayBonus
from ccnl_engine.compensation.holiday_bonus.services import bonus_base
from ccnl_engine.provenance.source.rule.models import ProvenanceStatus, RuleProvenance

_PROVENANCE = RuleProvenance(status=ProvenanceStatus.MISSING, note="test")


def _allowance(code: str) -> Allowance:
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": {
            "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "1"}]
        },
    })


def _clause(**changes: object) -> HolidayBonus:
    fields = {
        "rate": Decimal("0.12"),
        "base_allowances": ("IPO",),
        "payment_month": 7,
        "provenance": _PROVENANCE,
    }
    return HolidayBonus.model_validate({**fields, **changes})


def test_base_is_the_minimo_and_the_listed_allowances() -> None:
    """The seniority and an allowance not listed stay out."""
    chain = MonthlyPayChain(
        base=Decimal("2000.00"),
        seniority=Decimal("50.00"),
        allowances=(
            (_allowance("IPO"), Decimal("120.00")),
            (_allowance("SUPERMINIMO"), Decimal("300.00")),
        ),
    )
    assert bonus_base(chain, _clause()) == Decimal("2120.00")
    assert bonus_base(chain, _clause(base_allowances=())) == Decimal("2000.00")


@pytest.mark.parametrize(
    "changes",
    [
        {"rate": Decimal(0)},
        {"rate": Decimal("1.01")},
        {"payment_month": 1},
        {"payment_month": 13},
        {"extra": True},
    ],
    ids=["zero-rate", "rate-above-one", "january", "month-13", "unknown-field"],
)
def test_clause_rejects_invalid_values(changes: dict[str, object]) -> None:
    """A rate in (0, 1] and a payment month from February to December."""
    with pytest.raises(ValidationError):
        _clause(**changes)


def test_clause_accepts_the_bounds() -> None:
    """A whole month's pay in February or December is valid."""
    assert _clause(rate=Decimal(1), payment_month=2).payment_month == 2
    assert _clause(payment_month=12).rate == Decimal("0.12")
