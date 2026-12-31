"""Fiavet 2019 EBNT annex p. 92 and 2024 renewal art. 13 cc. 1-9."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "agenzie-viaggio-fiavet"
_DAY = date(2026, 3, 10)
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("award", "contributory"),
    [("984.41", True), ("180.00", False)],
    ids=["wage-share", "unemployment-top-up"],
)
def test_approved_ebnt_support_passes_through_the_payslip(
    award: str, contributory: bool
) -> None:
    """The approved award is 60% of EUR 1640.69 or 20% of EUR 900 NASpI.

    The fund confirms the amount and the caller attests its contributions.
    No extra fund contribution or second payment of the NASpI is generated.
    """
    bare = run("regular", 3, ccnl=_AGREEMENT)
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        events=(
            BonusEvent(
                _DAY,
                Decimal(award),
                kind="bilateral_income_support",
                support_contributions_due=contributory,
            ),
        ),
    )
    assert result.period_gross - bare.period_gross == Decimal(award)
    assert result.period_net - bare.period_net > 0
    assert (
        result.contribution_breakdown.employee > bare.contribution_breakdown.employee
    ) is contributory
    assert result.extra_months == bare.extra_months


def test_local_award_uses_the_targets_and_dates_of_the_local_agreement() -> None:
    """March dates and objectives attested: EUR 222 x 292/365 less EUR 12 = 165.60."""
    bare = run("regular", 3, ccnl=_AGREEMENT)
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        events=(BonusEvent(_DAY, Decimal("165.60"), tfr_relevant=False),),
    )
    assert bare.period_gross == Decimal("1640.69")
    assert result.period_gross == Decimal("1806.29")
    # Ordinary 1640.69 / 13.5 less 0.5% of rounded IVS base 1806 = 112.50.
    assert amount(result, "tfr_2026-03-regular") == Decimal("112.50")
