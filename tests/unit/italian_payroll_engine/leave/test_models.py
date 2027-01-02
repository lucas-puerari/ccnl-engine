"""Leave rules: tiers by seniority and date, month credit, permits and ramps.

CCNL Funzioni Centrali 2022-2024 art. 21 cc. 2, 4-5: 28 days, 26 for the
first three years of a first public employment; the CCNL 2025-2027 art. 21,
in force from 1 January 2027, gives 28 days to every worker.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.deadline.models import PermitDeadline
from italian_payroll_engine.leave.models import (
    LeaveEntitlementTier,
    LeaveRules,
)
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.permit.ramp.models import NewHireRamp, RampStep
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit

_RULES = LeaveRules(
    default_annual_days=Decimal(28),
    entitlement_tiers=(
        LeaveEntitlementTier(
            service_months_min=0, annual_days=Decimal(26), valid_until=date(2027, 1, 1)
        ),
        LeaveEntitlementTier(service_months_min=36, annual_days=Decimal(28)),
    ),
)


@pytest.mark.parametrize(
    ("months", "day", "days"),
    [
        (12, date(2026, 6, 1), 26),
        (12, date(2027, 1, 1), 28),
        (40, date(2026, 6, 1), 28),
        (None, date(2026, 6, 1), 28),
    ],
)
def test_tier_in_force_on_the_day(months: int | None, day: date, days: int) -> None:
    """The 26 days end on 1 January 2027; seniority unknown takes the default."""
    assert _RULES.annual_days(months, day) == Decimal(days)


@pytest.mark.parametrize(
    ("months", "roles", "expected"),
    [
        (None, frozenset({"group_a"}), 20),
        (120, frozenset({"group_a"}), 20),
        (121, frozenset({"group_a"}), 25),
        (121, frozenset({"group_b"}), 20),
        (217, frozenset({"group_a"}), 25),
        (217, frozenset({"group_b"}), 25),
        (121, frozenset(), 20),
    ],
)
def test_role_tier_requires_its_own_seniority(
    months: int | None, roles: frozenset[str], expected: int
) -> None:
    """The role-specific ten-year tier cannot apply at month 120 or to group B."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        entitlement_tiers=(
            LeaveEntitlementTier(annual_days=Decimal(20)),
            LeaveEntitlementTier(service_months_min=217, annual_days=Decimal(25)),
            LeaveEntitlementTier(
                service_months_min=121, annual_days=Decimal(25), role="group_a"
            ),
        ),
    )
    assert rules.annual_days(months, date(2026, 1, 31), roles) == Decimal(expected)


def test_tier_from_a_date() -> None:
    """A tier that starts later is not in force before."""
    tier = LeaveEntitlementTier(annual_days=Decimal(30), valid_from=date(2027, 1, 1))

    assert not tier.in_force(date(2026, 12, 31))
    assert tier.in_force(date(2027, 1, 1))


def _permit(**kwargs: object) -> PermitRules:
    values: dict[str, object] = {
        "bucket": LeaveBucket.ROL,
        "annual_hours": (PermitHours(hours=Decimal(56)),),
        **kwargs,
    }
    return PermitRules.model_validate(values)


@pytest.mark.parametrize(
    ("credit", "served", "expected"),
    [
        (MonthCredit.WHOLE_MONTH, 30, True),
        (MonthCredit.WHOLE_MONTH, 29, False),
        (MonthCredit.MORE_THAN_HALF, 16, True),
        (MonthCredit.MORE_THAN_HALF, 15, False),
        (MonthCredit.HALF_OR_MORE, 15, True),
        (MonthCredit.HALF_OR_MORE, 14, False),
        (MonthCredit.TWO_WEEKS, 13, False),
        (MonthCredit.TWO_WEEKS, 14, True),
        (MonthCredit.TWO_WEEKS, 15, True),
        # A cumulated month never credits a twelfth by itself: its days add up.
        (MonthCredit.CUMULATED, 30, False),
        (MonthCredit.TWENTY_SIXTHS, 30, False),
        (MonthCredit.TWENTY_SIXTHS_OR_CUMULATED, 30, False),
    ],
)
def test_month_credit(credit: MonthCredit, served: int, expected: bool) -> None:
    """A whole month, or more than fifteen days of a 30-day month."""
    assert credit.credits(served, 30) is expected


def test_permit_hours_by_employer_size() -> None:
    """Commercio Art. 158: 56 hours up to 15 employees, 72 above."""
    permit = _permit(
        annual_hours=(
            PermitHours(hours=Decimal(56)),
            PermitHours(hours=Decimal(72), headcount_above=15),
        )
    )

    assert permit.hours_for(15) == Decimal(56)
    assert permit.hours_for(16) == Decimal(72)


def test_permit_hours_by_subsector() -> None:
    """Turismo Art. 111: 104 hours, 108 for the stabilimenti balneari."""
    permit = _permit(
        annual_hours=(
            PermitHours(hours=Decimal(104)),
            PermitHours(hours=Decimal(108), subsectors=("stabilimenti_balneari",)),
            PermitHours(
                hours=Decimal(110),
                headcount_above=15,
                subsectors=("stabilimenti_balneari",),
            ),
        )
    )

    assert permit.hours_for(10) == Decimal(104)
    assert permit.hours_for(10, subsector="alberghi") == Decimal(104)
    assert permit.hours_for(10, subsector="stabilimenti_balneari") == Decimal(108)
    assert permit.hours_for(16, subsector="stabilimenti_balneari") == Decimal(110)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"bucket": LeaveBucket.FERIE},
        {"bucket": LeaveBucket.EX_FESTIVITA, "includes_ex_festivita": True},
        {"annual_hours": (PermitHours(hours=Decimal(1), headcount_above=15),)},
        {
            "annual_hours": (
                PermitHours(hours=Decimal(1)),
                PermitHours(hours=Decimal(2)),
            )
        },
        {"annual_hours": (PermitHours(hours=Decimal(1), subsectors=("x",)),)},
        {
            "annual_hours": (
                PermitHours(hours=Decimal(1)),
                PermitHours(hours=Decimal(2), subsectors=("x",), headcount_above=5),
            )
        },
    ],
)
def test_invalid_permit_is_rejected(kwargs: dict[str, object]) -> None:
    """Ferie, a pooled ex festività, no default size or two default sizes.

    Each set of sub-sectors needs its own tier without a size, and the
    employers of no sub-sector need theirs.
    """
    with pytest.raises(ValidationError):
        _permit(**kwargs)


def test_ramp_share_by_hire_date_and_months() -> None:
    """Commercio Art. 158: 0% before two years for the hires after 1 March 2011."""
    ramp = NewHireRamp(
        hired_after=date(2011, 3, 1),
        steps=(
            RampStep(service_months_min=0, share=Decimal(0)),
            RampStep(service_months_min=24, share=Decimal("0.5")),
        ),
    )

    assert ramp.share(date(2011, 3, 1), 0) == 1
    assert ramp.share(date(2026, 1, 1), 23) == 0
    assert ramp.share(date(2026, 1, 1), 24) == Decimal("0.5")


def test_ramp_gates_by_hire_window_and_employer_size() -> None:
    """Hires after ``hired_until`` and employers above the size accrue in full."""
    ramp = NewHireRamp(
        hired_after=date(2024, 2, 16),
        hired_until=date(2027, 2, 15),
        headcount_max=40,
        steps=(RampStep(service_months_min=0, share=Decimal(0)),),
    )

    assert ramp.share(date(2027, 2, 15), 0) == 0
    assert ramp.share(date(2027, 2, 16), 0) == 1
    assert (ramp.covers(40), ramp.covers(41)) == (True, False)


def test_ramp_skips_its_excluded_subsectors() -> None:
    """ANCC art. 147 (2024): the small imprese minori take their hours in full."""
    ramp = NewHireRamp(
        hired_after=date(2011, 12, 22),
        excluded_subsectors=("piccola_impresa_minore",),
        steps=(RampStep(service_months_min=0, share=Decimal(0)),),
    )

    assert ramp.covers(10)
    assert ramp.covers(10, "altro")
    assert not ramp.covers(10, "piccola_impresa_minore")


def test_ramp_must_start_at_zero_months() -> None:
    """A ramp whose first step is not at hire is rejected."""
    with pytest.raises(ValidationError, match="start at 0 months"):
        NewHireRamp(
            hired_after=date(2011, 3, 1),
            steps=(RampStep(service_months_min=12, share=Decimal(1)),),
        )


def test_rules_reject_a_pool_beside_its_ex_festivita() -> None:
    """A rol pool that includes the ex festività leaves no separate bucket."""
    with pytest.raises(ValidationError, match="distinct buckets"):
        LeaveRules(
            default_annual_days=Decimal(26),
            permits=(
                _permit(includes_ex_festivita=True),
                _permit(bucket=LeaveBucket.EX_FESTIVITA),
            ),
        )


def test_buckets_and_seniority_dependence() -> None:
    """The accrued buckets, and the days that change with the seniority."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        entitlement_tiers=(
            LeaveEntitlementTier(service_months_min=120, annual_days=Decimal(21)),
        ),
        ferie_accrual=FerieAccrual(),
        permits=(_permit(),),
    )

    assert rules.buckets == {LeaveBucket.FERIE, LeaveBucket.ROL}
    assert rules.days_depend_on_seniority(date(2026, 1, 1))
    assert not _RULES.buckets
    assert not LeaveRules(default_annual_days=Decimal(26)).days_depend_on_seniority(
        date(2026, 1, 1)
    )


def test_bucket_units() -> None:
    """Ferie and permit days are counted in days, the other permits in hours."""
    assert [b.unit for b in LeaveBucket] == [
        "days",
        "hours",
        "hours",
        "hours",
        "days",
        "hours",
        "hours",
        "hours",
    ]


def test_a_permit_deadline_names_buckets_with_permits() -> None:
    """A deadline of a bucket the CCNL accrues no permit of is rejected."""
    rules = LeaveRules(
        default_annual_days=Decimal(26),
        permits=(
            PermitRules(
                bucket=LeaveBucket.ROL, annual_hours=(PermitHours(hours=Decimal(56)),)
            ),
        ),
        permit_deadline=PermitDeadline(carry_until_month=6, buckets=(LeaveBucket.ROL,)),
    )
    assert rules.permit_deadline is not None
    with pytest.raises(ValidationError, match="permit_deadline"):
        rules.model_validate({
            **rules.model_dump(),
            "permit_deadline": {
                "carry_until_month": 6,
                "buckets": [LeaveBucket.EX_FESTIVITA],
            },
        })


@pytest.mark.parametrize(
    ("roles", "months", "days"),
    [
        ({"driver"}, 119, 22),
        ({"driver"}, 120, 25),
        ({"driver"}, None, 22),
        ({"driver", "guard"}, 120, 26),
        ({"driver", "clerk"}, 120, 25),
    ],
)
def test_seniority_selects_within_a_role_and_the_days_among_roles(
    roles: set[str], months: int | None, days: int
) -> None:
    """The tier reached in each role, then the better role."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        entitlement_tiers=tuple(
            LeaveEntitlementTier(
                service_months_min=reached, annual_days=Decimal(annual), role=role
            )
            for role, reached, annual in (
                ("guard", 0, 26),
                ("driver", 120, 25),
                ("driver", 0, 22),
            )
        ),
    )
    found = rules.annual_days(months, date(2026, 6, 1), frozenset(roles))
    assert found == Decimal(days)


def test_an_ended_tier_no_longer_makes_the_days_depend_on_seniority() -> None:
    """26 days for new hires until the end of 2026, then 28 for everyone."""
    assert _RULES.days_depend_on_seniority(date(2026, 12, 31))
    assert not _RULES.days_depend_on_seniority(date(2027, 1, 1))


def test_a_tier_after_one_month_needs_a_known_seniority() -> None:
    """Service not stated is no service: the days of the first month stay due."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        entitlement_tiers=(
            LeaveEntitlementTier(service_months_min=1, annual_days=Decimal(22)),
        ),
    )
    days = {m: rules.annual_days(m, date(2026, 6, 1)) for m in (None, 0, 1)}
    assert days == {None: Decimal(20), 0: Decimal(20), 1: Decimal(22)}
