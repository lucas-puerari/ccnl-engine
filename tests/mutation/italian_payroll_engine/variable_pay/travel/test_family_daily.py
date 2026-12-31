"""Family transfer rates for agreements with full or partial dependant pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.relocation.rules import family_daily
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_DAY = date(2026, 3, 10)
_RATE = Decimal("79.40")
_FAMILY = TravelAllowanceEvent(
    _DAY, 1, True, "none", relocation=True, dependants=1, dependent_children=1
)


@pytest.mark.parametrize(
    ("adult_share", "expected"), [(None, "206.44"), (Decimal("0.60"), "174.68")]
)
def test_family_rates_keep_full_adult_pay_unless_the_agreement_says_otherwise(
    adult_share: Decimal | None, expected: str
) -> None:
    """The worker gets the full rate; the child gets 60%, and the adult varies."""
    clause = CcnlTravelAllowance(
        expense_share=Decimal(1),
        relocation_child_share=Decimal("0.60"),
        relocation_dependant_share=adult_share,
    )
    assert family_daily(_FAMILY, TravelTerms(clause, "test"), _RATE) == Decimal(
        expected
    )


def test_family_itself_requires_a_contractual_share() -> None:
    """Solo transfers need no family clause; family transfers do."""
    alone = TravelAllowanceEvent(_DAY, 1, True, "none", relocation=True)
    assert family_daily(alone, None, _RATE) == _RATE
    for terms in (
        None,
        TravelTerms(CcnlTravelAllowance(expense_share=Decimal(1)), "test"),
    ):
        with pytest.raises(
            MissingRuleError, match="no diaria of a transfer for the family"
        ):
            family_daily(_FAMILY, terms, _RATE)
