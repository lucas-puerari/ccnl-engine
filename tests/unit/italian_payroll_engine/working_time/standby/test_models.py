"""Applicability of standby pay to the TFR base."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.working_time.standby.models import StandbyRules


@pytest.mark.parametrize(
    ("blanket", "level", "roles", "expected"),
    [
        (True, "OTHER", None, True),
        (False, "OTHER", {"continuous"}, False),
        (False, "ELIGIBLE", None, False),
        (False, "ELIGIBLE", {"continuous"}, True),
    ],
)
def test_only_blanket_or_certified_eligible_standby_enters_tfr(
    blanket: bool, level: str, roles: set[str] | None, expected: bool
) -> None:
    """A qualifying level alone cannot certify continuity."""
    rules = StandbyRules(
        in_tfr_base=blanket,
        turn_rate=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(30)
                ),
            )
        ),
        continuous_tfr_role="continuous",
        continuous_tfr_levels=("ELIGIBLE",),
    )
    assert (
        rules.tfr_applies(level, None if roles is None else frozenset(roles))
        is expected
    )
