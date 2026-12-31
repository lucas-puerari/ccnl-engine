"""Each fact of the run reaches the rule of the bucket it decides."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.patron.rules import PatronDay
from italian_payroll_engine.leave.accrual.rules import (
    accrue_month,
    ferie_month_service,
    month_service,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.models import LeaveEntitlementTier, LeaveRules
from italian_payroll_engine.leave.permit.models import (
    PermitExtraHours,
    PermitHours,
    PermitRules,
    SeniorityHours,
)
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_CLAUSE = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_D = Decimal


def _facts(**kwargs: object) -> AccrualFacts:
    values: dict[str, object] = {
        "year": 2026,
        "month": 1,
        "service": MonthService(served=31, days=31),
        "headcount": 20,
        "hired_on": date(2010, 1, 1),
        "seniority_months": 200,
        "roles": frozenset(),
        **kwargs,
    }
    return AccrualFacts(**values)  # type: ignore[arg-type]


def _permit(**kwargs: object) -> PermitRules:
    return PermitRules.model_validate({
        "bucket": LeaveBucket.ROL,
        "annual_hours": (PermitHours(hours=_D(40)),),
        **kwargs,
    })


def _extra(**kwargs: object) -> tuple[PermitExtraHours, ...]:
    return (
        PermitExtraHours.model_validate({
            "hours": _D(8),
            "provenance": _CLAUSE,
            **kwargs,
        }),
    )


def _rol(permit: PermitRules, **facts: object) -> tuple[Decimal, bool]:
    rules = LeaveRules(default_annual_days=_D(20), permits=(permit,))
    account = accrue_month(LeaveAccount(), rules, _facts(**facts))
    balance = account.balance(LeaveBucket.ROL, 2026)
    return balance.accrued_twelfths, balance.exact


def test_ferie_service_changes_only_under_the_whole_absence_clause() -> None:
    """Keep a partial suspension separate from hiring and from wholly unpaid months."""
    suspended = MonthService(26, 31, known=False, working=22, weekdays=19)
    employed = MonthService(31, 31, working=26, weekdays=23)
    assert (
        ferie_month_service(_facts(service=suspended), whole_absence=True) is suspended
    )
    partial = _facts(service=suspended, employment=employed, unpaid_share=_D("0.2"))
    assert ferie_month_service(partial, whole_absence=False) is suspended
    kept = ferie_month_service(partial, whole_absence=True)
    assert (kept.served, kept.working, kept.weekdays, kept.known) == (31, 26, 23, False)
    wholly = _facts(service=suspended, employment=employed, unpaid_share=_D(1))
    lost = ferie_month_service(wholly, whole_absence=True)
    assert (lost.served, lost.working, lost.weekdays, lost.known) == (0, 0, 0, False)


def test_the_weekdays_of_a_month_that_starts_on_one() -> None:
    """July 2026 starts on a Wednesday: 23 days from Monday to Friday.

    Hired on the 16th, a Thursday: 12 of them.
    """
    period = EmploymentPeriod(date(2026, 7, 16))
    service = month_service(2026, 7, period, frozenset(), known=True)

    assert (service.weekdays, service.month_weekdays) == (12, 23)


@pytest.mark.parametrize(
    ("roles", "days"), [(frozenset({"tutor"}), 25), (frozenset(), 20), (None, 20)]
)
def test_the_ferie_of_a_role(roles: frozenset[str] | None, days: int) -> None:
    """The holder of the role has 25 days a year, anyone else 20."""
    rules = LeaveRules(
        default_annual_days=_D(20),
        entitlement_tiers=(
            LeaveEntitlementTier(
                service_months_min=0, annual_days=_D(25), role="tutor"
            ),
        ),
        ferie_accrual=FerieAccrual(month_credit=MonthCredit.HALF_OR_MORE),
    )
    account = accrue_month(LeaveAccount(), rules, _facts(roles=roles))

    assert account.balance(LeaveBucket.FERIE, 2026).accrued_twelfths == days


@pytest.mark.parametrize(
    ("first_level", "named", "hours"),
    [(True, _D(16), 16), (True, None, 40), (False, _D(16), 40), (False, None, 40)],
)
def test_the_hours_of_a_first_level_apprentice(
    first_level: bool, named: Decimal | None, hours: int
) -> None:
    """The figure the CCNL names for one, else the hours of everyone."""
    permit = _permit(first_level_hours=named)

    assert _rol(permit, first_level=first_level) == (_D(hours), True)


@pytest.mark.parametrize(
    ("weekly", "accrued"), [(21, (48, True)), (17, (40, True)), (None, (40, False))]
)
def test_the_hours_of_a_rotation_of_21_shifts(
    weekly: int | None, accrued: tuple[int, bool]
) -> None:
    """Eight hours more at 21 weekly shifts, unknown when not stated."""
    permit = _permit(extra_hours=_extra(min_weekly_shifts=21))

    assert _rol(permit, weekly_shifts=weekly) == (_D(accrued[0]), accrued[1])


@pytest.mark.parametrize(
    ("hired", "roles", "accrued"),
    [
        (date(2012, 12, 31), frozenset({"sector_1979"}), (48, True)),
        (date(2013, 1, 1), frozenset({"sector_1979"}), (40, True)),
        (date(2012, 12, 31), None, (40, False)),
        (date(2013, 1, 1), None, (40, True)),
    ],
)
def test_the_hours_of_those_in_service_on_a_day(
    hired: date, roles: frozenset[str] | None, accrued: tuple[int, bool]
) -> None:
    """Hired by the end of 2012 with the role; a later hire needs no role stated."""
    permit = _permit(
        extra_hours=_extra(role="sector_1979", hired_by=date(2012, 12, 31))
    )

    assert _rol(permit, hired_on=hired, roles=roles) == (_D(accrued[0]), accrued[1])


@pytest.mark.parametrize(
    ("months", "accrued"), [(120, (48, True)), (119, (40, True)), (None, (40, False))]
)
def test_the_hours_of_a_length_of_service(
    months: int | None, accrued: tuple[int, bool]
) -> None:
    """Eight hours more from ten years of service, on top of the 40."""
    permit = _permit(
        seniority_hours=(SeniorityHours(service_months_min=120, hours=_D(8)),)
    )

    assert _rol(permit, seniority_months=months) == (_D(accrued[0]), accrued[1])


@pytest.mark.parametrize(
    ("headcount", "year", "hours"), [(15, 2025, 8), (16, 2025, 10), (16, 2026, 18)]
)
def test_the_patron_day_reads_the_size_and_the_date(
    headcount: int, year: int, hours: int
) -> None:
    """Ten hours above 15 employees, eight more from 2026: a year in one month."""
    patron = PermitRules(
        bucket=LeaveBucket.PATRONO,
        annual_hours=(
            PermitHours(hours=_D(8)),
            PermitHours(hours=_D(10), headcount_above=15),
        ),
        patron_day=True,
        extra_hours=_extra(valid_from=date(2026, 1, 1)),
    )
    facts = _facts(year=year, headcount=headcount, patron=PatronDay(date(year, 1, 20)))
    rules = LeaveRules(default_annual_days=_D(20), permits=(patron,))
    account = accrue_month(LeaveAccount(), rules, facts)

    balance = account.balance(LeaveBucket.PATRONO, year)
    assert (balance.accrued, balance.exact) == (_D(hours), True)


def test_the_days_of_the_fractions_of_the_year_are_kept() -> None:
    """Eight days of June after nine of May: 17 summed, a rateo reached.

    The rule cumulates the days of the fractions, 16 or more a month.
    """
    rules = LeaveRules(
        default_annual_days=_D(24),
        ferie_accrual=FerieAccrual(month_credit=MonthCredit.CUMULATED),
    )
    before = LeaveBalance(LeaveBucket.FERIE, 2026, _D(0), _D(0), fraction_days=9)
    service = MonthService(served=8, days=30)
    account = accrue_month(
        LeaveAccount((before,)), rules, _facts(month=6, service=service)
    )

    ferie = account.balance(LeaveBucket.FERIE, 2026)
    assert (ferie.accrued_twelfths, ferie.fraction_days) == (_D(24), 17)


@pytest.mark.parametrize("ratio", [_D("0.5"), None])
def test_the_days_keep_the_hours_of_the_month_the_hours_do_not(
    ratio: Decimal | None,
) -> None:
    """A half-time month: 22 days that weigh 11, 20 hours of 40 of ROL.

    The hours mature already at the hours of the month: no weight is kept.
    """
    rules = LeaveRules(
        default_annual_days=_D(22),
        ferie_accrual=FerieAccrual(month_credit=MonthCredit.HALF_OR_MORE),
        permits=(_permit(month_credit=MonthCredit.HALF_OR_MORE),),
    )
    facts = _facts(part_time_ratio=_D("0.5"), hours_ratio=ratio)
    account = accrue_month(LeaveAccount(), rules, facts)

    ferie = account.balance(LeaveBucket.FERIE, 2026)
    rol = account.balance(LeaveBucket.ROL, 2026)
    lots = None if ratio is None else ((_D(22), ratio),)
    assert (ferie.accrued_twelfths, ferie.hours_lots) == (_D(22), lots)
    assert (rol.accrued_twelfths, rol.hours_lots) == (_D(20), None)


@pytest.mark.parametrize(
    ("clause", "ratio", "twelfths"),
    [
        # Three days of five: 20 x 3/5 = 12 days a year.
        (True, "0.6", "12"),
        # Every day worked: the ratio is not stated.
        (True, None, "20"),
        # A contract without the clause keeps the whole days.
        (False, "0.6", "20"),
    ],
)
def test_the_ferie_of_a_vertical_week(
    *, clause: bool, ratio: str | None, twelfths: str
) -> None:
    """The days of a year follow the days worked of the week, if a clause says so."""
    rules = LeaveRules(
        default_annual_days=_D(20),
        vertical_week_prorated=clause,
        ferie_accrual=FerieAccrual(month_credit=MonthCredit.HALF_OR_MORE),
    )
    facts = _facts(vertical_week_ratio=None if ratio is None else _D(ratio))
    account = accrue_month(LeaveAccount(), rules, facts)
    balance = account.balance(LeaveBucket.FERIE, 2026)
    assert balance.accrued_twelfths == _D(twelfths)
