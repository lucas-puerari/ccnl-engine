"""Direct tests of fund awards passed through a payroll earning."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.working_time.handlers import _inps_delta

_DAY = date(2026, 3, 10)
_AWARD = Decimal(999)


@pytest.mark.parametrize("contributory", [True, False])
def test_fund_award_requires_the_caller_contribution_classification(
    contributory: bool,
) -> None:
    """The attested exception applies to the fund alone, not ordinary earnings."""
    event = BonusEvent(
        _DAY, _AWARD, "bilateral_income_support", support_contributions_due=contributory
    )
    assert _inps_delta(event, _AWARD) == (_AWARD if contributory else 0)
    assert _inps_delta(BonusEvent(_DAY, _AWARD), _AWARD) == _AWARD
    assert _inps_delta(AbsenceEvent(_DAY, Decimal(1)), -_AWARD) == -_AWARD


def test_no_inps_default_is_inferred_for_a_fund_award() -> None:
    """An award with no contribution facts is rejected, not presumed exempt."""
    with pytest.raises(InvalidInputError, match="support_contributions_due"):
        BonusEvent(_DAY, _AWARD, "bilateral_income_support")
    with pytest.raises(InvalidInputError, match="only for bilateral"):
        BonusEvent(_DAY, _AWARD, support_contributions_due=False)
