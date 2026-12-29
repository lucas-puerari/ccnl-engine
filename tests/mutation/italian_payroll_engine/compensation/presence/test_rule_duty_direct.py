"""Direct eligibility and payment fractions for presence allowances."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance
from italian_payroll_engine.compensation.presence.rules import (
    _duty_share,
    _eligible,
    _paid_fraction,
)

_DAY = date(2026, 3, 10)


def _rule(**updates: object) -> DailyPresenceAllowance:
    """Construct an isolated rule using a catalog rate.

    Returns:
        A daily rule with the requested eligibility conditions.
    """
    parameters = load_ccnl("trasporto-aereo-assaeroporti").parameters
    assert parameters.daily_presence_allowances
    original = parameters.daily_presence_allowances[0]
    return original.model_copy(
        update={
            "role": None,
            "excluded_role": None,
            "eligible_levels": None,
            "ferie_from": None,
            "tabellare_divisors": {},
            "duty_floor": None,
            "day_kind": "work",
            **updates,
        }
    )


def test_duty_share_missing_and_zero_hours() -> None:
    """Missing days or floor is unknown; zero hours do not get a floor."""
    rule = _rule(duty_floor=Decimal("0.5"))
    assert _duty_share(rule, None) is None
    assert _duty_share(_rule(), ((Decimal(1), Decimal(2)),)) is None
    assert _duty_share(rule, ()) == Decimal(0)
    assert _duty_share(
        rule,
        ((Decimal(0), Decimal(4)), (Decimal(1), Decimal(4)), (Decimal(4), Decimal(4))),
    ) == Decimal("1.5")


@pytest.mark.parametrize(
    ("updates", "roles", "level", "expected"),
    [
        ({"role": "desk"}, frozenset(), "4", False),
        ({"role": "desk"}, frozenset({"desk"}), "4", True),
        ({"excluded_role": "desk"}, frozenset({"desk"}), "4", False),
        ({"eligible_levels": frozenset({"4"})}, frozenset(), None, False),
        ({"eligible_levels": frozenset({"4"})}, frozenset(), "4", True),
    ],
)
def test_eligible_conditions(
    updates: dict[str, object], roles: frozenset[str], level: str | None, expected: bool
) -> None:
    """Each role and level restriction is evaluated independently."""
    assert _eligible(_rule(**updates), roles, _DAY, level) is expected


def test_rate_must_apply_on_the_day() -> None:
    """An otherwise eligible allowance is not paid before its first rate."""
    rate = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2024, 1, 1),
                valid_until=date(2025, 1, 1),
                gap_kind=SalaryGapKind.NOT_APPLICABLE,
            ),
            ValidityPeriod(
                valid_from=date(2025, 1, 1), valid_until=None, value=Decimal(2)
            ),
        )
    )
    rule = _rule(rate=rate)
    assert _eligible(rule, frozenset(), date(2024, 12, 31), "4") is False
    assert _eligible(rule, frozenset(), date(2025, 1, 1), "4") is True


def test_fraction_selects_duty_and_ordinary_days() -> None:
    """Certified days override attendance; ordinary days count ferie only when due."""
    duty = ((Decimal(1), Decimal(4)),)
    assert (
        _paid_fraction(_rule(duty_floor=Decimal("0.5")), _DAY, 3, 2, Decimal(1), None)
        is None
    )
    assert _paid_fraction(
        _rule(duty_floor=Decimal("0.5")), _DAY, 3, 2, Decimal(1), duty
    ) == Decimal("0.5")
    assert _paid_fraction(_rule(), _DAY, 3, 2, Decimal(1), duty) == Decimal(3)
    assert _paid_fraction(
        _rule(day_kind="site"), _DAY, 3, 2, Decimal(1), duty
    ) == Decimal(2)
    assert _paid_fraction(_rule(), _DAY, None, None, Decimal(0), None) is None
    ferie = _rule(ferie_from=date(2026, 3, 10))
    assert _paid_fraction(ferie, _DAY, None, None, Decimal(2), None) == Decimal(2)
    assert _paid_fraction(ferie, date(2026, 3, 9), None, None, Decimal(2), None) is None
