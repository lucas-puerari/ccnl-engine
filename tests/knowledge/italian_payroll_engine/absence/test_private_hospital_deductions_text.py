"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 34(7), 41 and 58.

PDF p. 49, 'per il numero di ore non recuperate'; p. 54, 'corrispondente
al ritardo stesso'; p. 88, 'sulla base di 1/26'. The caller states the
hours actually deductible, not excused delays or recovered permission.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    TerminationCause,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"
_DAY = date(2026, 3, 10)


def _deduction(*events: AbsenceEvent, level: str = "A1") -> Decimal:
    """Calculate a regular March payroll with the stated unpaid events.

    Returns:
        The sum of the absence deductions in that run.
    """
    result = commercio_run(*events, ccnl_id=_CCNL, level_code=level)
    return sum(
        (item.amount for item in result.pay_items if item.kind == "absence_deduction"),
        Decimal(0),
    )


def test_ordinary_lateness_loses_only_the_hours_missed() -> None:
    """One ordinary hour loses 1,506.44 / 26 / 6 = 9.66; excused loses zero."""
    event = AbsenceEvent(_DAY, Decimal(1), no_pay_due=False, suspends_accrual=False)
    assert _deduction(event) == Decimal("9.66")
    assert _deduction() == Decimal(0)


@pytest.mark.parametrize(
    ("working_days", "hours", "lost"),
    [(1, 6, "57.94"), (None, 2, "19.31")],
    ids=["full-day", "two-hours"],
)
def test_unpaid_absence_uses_the_daily_or_hourly_quota(
    working_days: int | None, hours: int, lost: str
) -> None:
    """One day is 1,506.44 / 26; two hours is 1,506.44 / 26 / 6 x 2."""
    event = AbsenceEvent(
        _DAY,
        Decimal(hours),
        working_days=working_days,
        no_pay_due=working_days is not None,
        suspends_accrual=False,
    )
    assert _deduction(event) == Decimal(lost)


def test_unpaid_absence_uses_the_38_hour_divisor() -> None:
    """D4: two hours lose 2,209.98 x 2 / (26 x 6.33) = 26.86."""
    event = AbsenceEvent(_DAY, Decimal(2), no_pay_due=False, suspends_accrual=False)
    assert _deduction(event, level="D4") == Decimal("26.86")


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
@pytest.mark.parametrize("week_days", [6, None])
def test_absence_ends_with_employment(
    cause: TerminationCause, week_days: int | None
) -> None:
    """Art. 58: five days (11-14 and 16 March), at 1,467.45 / 26 = 56.44."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 11), Decimal(54), end_date=date(2026, 3, 20), working_days=9
        ),
        ccnl_id=_CCNL,
        level_code="A",
        full_time_week_days=week_days,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), date(2026, 3, 16), ended_by=cause
        ),
    )
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("282.20")
    ]


def test_only_employed_absence_hours_are_deducted() -> None:
    """20 of 36 hours, at 1,467.45 / 26 / 6 = 188.13 in all."""
    result = commercio_run(
        AbsenceEvent(date(2026, 3, 11), Decimal(36), end_date=date(2026, 3, 20)),
        ccnl_id=_CCNL,
        level_code="A",
        full_time_week_days=6,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 16)),
    )
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("188.13")
    ]


def test_absence_starting_after_the_end_is_invalid() -> None:
    """An event with no overlap is rejected rather than silently dropped."""
    with pytest.raises(
        InvalidInputError, match="AbsenceEvent of 2026-03-17 is outside the employment"
    ):
        commercio_run(
            AbsenceEvent(date(2026, 3, 17), Decimal(6)),
            ccnl_id=_CCNL,
            level_code="A",
            employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 16)),
        )


def test_closed_basis_includes_awards_and_leaves_monthly_allowances_whole() -> None:
    """D: (1953.87 + 51.60 + 100 + 103.29) / 26 = 84.95 lost.

    One daytime OT hour is still 16.20 on the closed Art. 58 basis.
    Protected coordination (129.11) enters neither quota and stays whole.
    """
    result = commercio_run(
        AbsenceEvent(_DAY, Decimal(6), working_days=1),
        OvertimeEvent(date(2026, 3, 11), Decimal(1)),
        ccnl_id=_CCNL,
        level_code="D",
        roles=frozenset({
            "legacy_health_profession",
            "radiation_risk",
            "protected_healthcare_coordinator",
        }),
        individual_elements=(IndividualElement("frozen_ria", Decimal(100)),),
        employment_period=EmploymentPeriod(date(1999, 1, 1)),
    )
    assert result.unpaid_absence_deduction == Decimal("84.95")
    assert result.period_gross == Decimal("2354.07")


def test_radiation_full_month_unpaid_but_paid_leave_preserves_it() -> None:
    """A1: 1506.44 + 103.29 = 1609.73 lost for a whole unpaid month only."""
    unpaid = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(156),
        end_date=date(2026, 3, 31),
        working_days=26,
        no_pay_due=True,
    )
    paid = AbsenceEvent(_DAY, Decimal(6), working_days=1, reason="bereavement")
    lost, kept = (
        commercio_run(
            e, ccnl_id=_CCNL, level_code="A1", roles=frozenset({"radiation_risk"})
        )
        for e in (unpaid, paid)
    )
    assert lost.unpaid_absence_deduction == Decimal("1609.73")
    assert lost.paid_gross == Decimal("0.00")
    assert kept.unpaid_absence_deduction == Decimal("0.00")
    assert kept.paid_gross == Decimal("1609.73")


def test_certified_therapy_takes_the_58_quota_but_ordinary_sickness_does_not() -> None:
    """Art. 43 p. 59 points certified days to Art. 58; ordinary carenza stays global.

    A1: 1506.44 / 26 = 57.94. Ordinary carenza also pays the daily
    radiation allowance (103.29 / 26 = 3.97), or 61.91 in all.
    """
    ordinary = SicknessEpisode("ordinary", _DAY, _DAY)
    certified = SicknessEpisode("therapy", _DAY, _DAY, excluded_comporto_days=(_DAY,))
    roles = frozenset({"radiation_risk"})
    regular = commercio_run(ordinary, ccnl_id=_CCNL, level_code="A1", roles=roles)
    protected = commercio_run(certified, ccnl_id=_CCNL, level_code="A1", roles=roles)
    assert regular.period_gross == Decimal("1671.64")
    assert protected.period_gross == Decimal("1667.67")


def test_only_unrecovered_permission_hours_are_deducted() -> None:
    """February permission: three hours out, two recovered, one loses 9.66."""
    unrecovered = AbsenceEvent(
        _DAY, Decimal(3 - 2), no_pay_due=False, suspends_accrual=False
    )
    assert _deduction(unrecovered) == Decimal("9.66")
    assert _deduction() == Decimal(0)
