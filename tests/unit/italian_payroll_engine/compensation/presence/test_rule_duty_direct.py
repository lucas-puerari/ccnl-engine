"""Direct eligibility and payment fractions for presence allowances."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.duration.rules import DutyIncrease
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.presence.inputs import validate_qualifying_days
from italian_payroll_engine.compensation.presence.rules import (
    _duty_share,
    _eligible,
    _paid_fraction,
    add_daily_presence,
)
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.presence.models import (
        DailyPresenceAllowance,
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
        ({"excluded_role": ("desk", "teller")}, frozenset({"teller"}), "4", False),
        ({"excluded_role": ("desk", "teller")}, frozenset({"cash"}), "4", True),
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


def test_declared_fractions_do_not_fall_back_to_ordinary_attendance() -> None:
    """Unknown and zero declared days differ; fractional quantities are preserved."""
    rule = _rule(day_kind="declared")
    assert _paid_fraction(rule, _DAY, 3, Decimal(1), None) is None
    assert (
        _paid_fraction(rule, _DAY, 3, Decimal(1), None, {"other": Decimal(1)}) is None
    )
    for days in (Decimal(0), Decimal("1.5")):
        assert (
            _paid_fraction(rule, _DAY, 3, Decimal(1), None, {rule.code: days}) == days
        )


@pytest.mark.parametrize(
    ("value", "field", "message"),
    [
        (
            ("code",),
            "",
            "a mapping of allowance codes to qualifying days; got ('code',)",
        ),
        ({1: Decimal(1)}, "", "a str; got 1"),
        ({"code": Decimal("31.01")}, ".code", "a finite Decimal >= 0 and <= 31"),
        ({"code": Decimal("-0.01")}, ".code", "a finite Decimal >= 0 and <= 31"),
        ({"code": 1}, ".code", "a finite Decimal >= 0 and <= 31"),
    ],
)
def test_qualifying_days_reject_invalid_facts(
    value: object, field: str, message: str
) -> None:
    """An invalid mapping or day quantity is not taken as zero attendance."""
    with pytest.raises(InvalidInputError) as error:
        validate_qualifying_days(value, owner="PeriodFacts")
    assert error.value.field == f"PeriodFacts.qualifying_presence_days{field}"
    assert error.value.feature == "presence_allowances"
    assert str(error.value).startswith(f"{error.value.field} must be {message}")


def test_qualifying_days_accept_unknown_and_certified_fractions() -> None:
    """There is no unknown-to-zero conversion and both endpoints are valid."""
    for value in (
        None,
        {},
        {"one": Decimal(0), "two": Decimal(31), "three": Decimal("0.5")},
    ):
        validate_qualifying_days(value, owner="PeriodFacts")


def test_fraction_selects_duty_and_ordinary_days() -> None:
    """Certified days override attendance; ordinary days count ferie only when due."""
    duty = ((Decimal(1), Decimal(4)),)
    assert (
        _paid_fraction(_rule(duty_floor=Decimal("0.5")), _DAY, 3, Decimal(1), None)
        is None
    )
    assert _paid_fraction(
        _rule(duty_floor=Decimal("0.5")), _DAY, 3, Decimal(1), duty
    ) == Decimal("0.5")
    assert _paid_fraction(_rule(), _DAY, 3, Decimal(1), duty) == Decimal(3)
    assert _paid_fraction(_rule(day_kind="site"), _DAY, 2, Decimal(1), duty) == Decimal(
        2
    )
    assert _paid_fraction(_rule(), _DAY, None, Decimal(0), None) is None
    ferie = _rule(ferie_from=date(2026, 3, 10))
    assert _paid_fraction(ferie, _DAY, None, Decimal(2), None) == Decimal(2)
    assert _paid_fraction(ferie, date(2026, 3, 9), None, Decimal(2), None) is None


def test_desk_premium_multiplies_the_floored_fraction() -> None:
    """Six desk hours exceed the floor and earn .75 x 1.2 = .90 days."""
    rule = _rule(
        duty_floor=Decimal(".5"),
        duty_increase=DutyIncrease(
            threshold=Decimal(5),
            cap=Decimal(".2"),
            further_increase=Decimal(".14"),
        ),
    )
    assert _duty_share(rule, ((Decimal(6), Decimal(8)),)) == Decimal(".90")


def test_unknown_attendance_does_not_stop_a_later_eligible_allowance() -> None:
    """Three certified days at 2.50 pay 7.50 despite missing site attendance."""
    rate = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal("2.50")),
        )
    )
    missing = _rule(code="SITE", day_kind="site")
    eligible = _rule(
        code="CERTIFIED",
        description="Certified days",
        day_kind="eligible",
        eligible_levels=frozenset({"4"}),
        rate=rate,
        tfr_relevant=False,
    )
    empty = MonthlyPayChain(Decimal(1000), Decimal(0), ())
    paid = add_daily_presence(
        empty,
        (missing, eligible),
        _DAY,
        frozenset(),
        None,
        None,
        eligible_days=3,
        level="4",
    )
    ((line, amount),) = paid.allowances
    assert (line.code, line.description, amount) == (
        "CERTIFIED",
        "Certified days",
        Decimal("7.50"),
    )
    assert (
        line.months_per_year,
        line.tfr_relevant,
        line.apprenticeship_pct_relevant,
        line.part_time_proportionable,
    ) == (12, False, False, False)
    assert (line.monthly, line.provenance) == (rate, eligible.provenance)


def test_incompatible_brackets_report_the_presence_feature() -> None:
    """The worker cannot be paid two exclusive allowances for one day."""
    bracket = _rule(exclusive_group="desk")
    chain = MonthlyPayChain(Decimal(1000), Decimal(0), ())
    with pytest.raises(InvalidInputError) as caught:
        add_daily_presence(chain, (bracket, bracket), _DAY, frozenset(), 1, None)
    assert caught.value.feature == "presence_allowances"


def test_an_allowance_of_the_ferie_alone_reads_no_attendance() -> None:
    """Two days of leave pay two; a month without leave pays nothing."""
    rate = TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal("2.50")),
        )
    )
    rule = _rule(day_kind="ferie", ferie_from=date(2026, 3, 10), rate=rate)
    paid = [
        add_daily_presence(
            MonthlyPayChain(Decimal(1000), Decimal(0), ()),
            (rule,),
            _DAY,
            frozenset(),
            20,
            20,
            Decimal(ferie),
            eligible_days=20,
        ).allowances
        for ferie in (2, 0)
    ]

    assert [[amount for _, amount in month] for month in paid] == [
        [Decimal("5.00")],
        [],
    ]
