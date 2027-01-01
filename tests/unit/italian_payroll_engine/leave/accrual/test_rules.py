"""Monthly accrual: days served, month rule, seniority, ramp and part time."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.patron.rules import PatronDay
from italian_payroll_engine.leave.accrual.rules import accrue_month, month_service
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.models import LeaveEntitlementTier, LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.permit.ramp.models import NewHireRamp, RampStep
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit

_ROL = PermitRules(
    bucket=LeaveBucket.ROL,
    annual_hours=(
        PermitHours(hours=Decimal(56)),
        PermitHours(hours=Decimal(72), headcount_above=15),
    ),
    month_credit=MonthCredit.WHOLE_MONTH,
    ramp=NewHireRamp(
        hired_after=date(2011, 3, 1),
        steps=(
            RampStep(service_months_min=0, share=Decimal(0)),
            RampStep(service_months_min=24, share=Decimal("0.5")),
        ),
    ),
)
_EX_FEST = PermitRules(
    bucket=LeaveBucket.EX_FESTIVITA, annual_hours=(PermitHours(hours=Decimal(32)),)
)
_RULES = LeaveRules(
    default_annual_days=Decimal(20),
    entitlement_tiers=(
        LeaveEntitlementTier(service_months_min=120, annual_days=Decimal(21)),
    ),
    ferie_accrual=FerieAccrual(month_credit=MonthCredit.MORE_THAN_HALF),
    permits=(_ROL, _EX_FEST),
)
_WHOLE = MonthService(served=31, days=31)


def _facts(**kwargs: object) -> AccrualFacts:
    values: dict[str, object] = {
        "year": 2026,
        "month": 1,
        "service": _WHOLE,
        "headcount": 20,
        "hired_on": date(2010, 1, 1),
        "seniority_months": 200,
        **kwargs,
    }
    return AccrualFacts(**values)  # type: ignore[arg-type]


def _credits(facts: AccrualFacts) -> dict[LeaveBucket, tuple[Decimal, bool]]:
    account = accrue_month(LeaveAccount(), _RULES, facts)
    return {b.bucket: (b.accrued_twelfths, b.exact) for b in account.balances}


def test_whole_month_accrues_every_bucket() -> None:
    """A twelfth of 21 days, 72 hours of ROL and 32 of ex festività."""
    assert _credits(_facts()) == {
        LeaveBucket.FERIE: (Decimal(21), True),
        LeaveBucket.ROL: (Decimal(72), True),
        LeaveBucket.EX_FESTIVITA: (Decimal(32), True),
    }


def test_month_fraction_follows_each_rule() -> None:
    """16 days of 31: ferie and ROL follow their rules, ex festività has none.

    Ferie (more than 15 days) accrue, ROL (whole months) does not, ex
    festività accrue nothing and turn inexact.
    """
    credited = _credits(_facts(service=MonthService(served=16, days=31)))

    assert credited == {
        LeaveBucket.FERIE: (Decimal(21), True),
        LeaveBucket.ROL: (Decimal(0), True),
        LeaveBucket.EX_FESTIVITA: (Decimal(0), False),
    }


def test_unknown_facts_turn_the_balance_inexact() -> None:
    """Unknown seniority, hire date and absences: default days, first step."""
    credited = _credits(
        _facts(
            seniority_months=None,
            hired_on=None,
            service=MonthService(served=31, days=31, known=False),
        )
    )

    assert credited == {
        LeaveBucket.FERIE: (Decimal(20), False),
        LeaveBucket.ROL: (Decimal(0), False),
        LeaveBucket.EX_FESTIVITA: (Decimal(32), False),
    }


def test_new_hire_ramp_and_part_time() -> None:
    """Hired 1 January 2024: 50% of 56 hours (10 employees) at half time."""
    credited = _credits(
        _facts(
            hired_on=date(2024, 1, 1),
            headcount=10,
            part_time_ratio=Decimal("0.5"),
        )
    )

    assert credited[LeaveBucket.ROL] == (Decimal(14), True)
    assert credited[LeaveBucket.EX_FESTIVITA] == (Decimal(16), True)


@pytest.mark.parametrize(("headcount", "hours"), [(15, Decimal(0)), (16, Decimal(72))])
def test_ramp_of_small_employers_only(headcount: int, hours: Decimal) -> None:
    """A ramp up to 15 employees: a 2026 hire of a larger employer accrues all."""
    ramp = _ROL.ramp.model_copy(update={"headcount_max": 15})  # type: ignore[union-attr]
    rules = _RULES.model_copy(
        update={"permits": (_ROL.model_copy(update={"ramp": ramp}),)}
    )
    facts = _facts(hired_on=date(2026, 1, 1), headcount=headcount)
    account = accrue_month(LeaveAccount(), rules, facts)

    rol = next(b for b in account.balances if b.bucket is LeaveBucket.ROL)
    assert (rol.accrued_twelfths, rol.exact) == (hours, True)


@pytest.mark.parametrize(
    ("hired", "months"),
    [(date(2024, 1, 31), 24), (date(2024, 3, 1), 23), (date(2024, 2, 28), 24)],
)
def test_months_since_hire_at_month_end(hired: date, months: int) -> None:
    """Whole months completed on 28 February 2026."""
    facts = _facts(hired_on=hired, month=2, service=MonthService(28, 28))

    assert facts.months_since_hire() == months


def test_months_since_hire_without_a_hire_date() -> None:
    """No hire date, no count."""
    assert _facts(hired_on=None).months_since_hire() is None


def test_month_service_within_the_employment_less_suspended_days() -> None:
    """Hired 10 March, two suspended days: 20 of 31 days served."""
    service = month_service(
        2026,
        3,
        EmploymentPeriod(date(2026, 3, 10), date(2026, 12, 31)),
        frozenset({date(2026, 3, 12), date(2026, 3, 13), date(2026, 2, 1)}),
        known=True,
    )

    assert (service.served, service.days, service.whole) == (20, 31, False)


def test_month_service_without_an_employment_counts_every_day() -> None:
    """An employment not stated serves the whole month."""
    service = month_service(2026, 2, None, frozenset(), known=False)

    assert (service.served, service.days, service.known) == (28, 28, False)


def test_ferie_without_accrual_rules_accrue_nothing() -> None:
    """A CCNL that states no ferie accrual credits only its permits."""
    rules = LeaveRules(default_annual_days=Decimal(26), permits=(_EX_FEST,))
    account = accrue_month(LeaveAccount(), rules, _facts())

    assert [b.bucket for b in account.balances] == [LeaveBucket.EX_FESTIVITA]


@pytest.mark.parametrize(
    ("period", "suspended", "served"),
    [
        # Suspended on the first and the last day of the month: 29 of 31.
        (None, {date(2026, 3, 1), date(2026, 3, 31)}, 29),
        # An employment ended before the month serves none of it.
        (EmploymentPeriod(date(2025, 1, 1), date(2026, 2, 28)), set(), 0),
        # Every day suspended: none served.
        (
            EmploymentPeriod(date(2026, 3, 30), date(2026, 3, 31)),
            {date(2026, 3, 30), date(2026, 3, 31)},
            0,
        ),
    ],
)
def test_month_service_at_its_edges(
    period: EmploymentPeriod | None, suspended: set[date], served: int
) -> None:
    """The first and last day count, and nothing goes below zero."""
    service = month_service(2026, 3, period, frozenset(suspended), known=True)

    assert service.served == served


def test_a_ramp_without_the_hire_date_takes_its_first_step() -> None:
    """A first step of 50%: half of the 72 hours, inexact."""
    ramp = NewHireRamp(
        hired_after=date(2011, 3, 1),
        steps=(RampStep(service_months_min=0, share=Decimal("0.5")),),
    )
    rules = _RULES.model_copy(
        update={"permits": (_ROL.model_copy(update={"ramp": ramp}),)}
    )
    account = accrue_month(LeaveAccount(), rules, _facts(hired_on=None))

    rol = next(b for b in account.balances if b.bucket is LeaveBucket.ROL)
    assert (rol.accrued_twelfths, rol.exact) == (Decimal(36), False)


@pytest.mark.parametrize(("tiers", "exact"), [(True, False), (False, True)])
def test_unknown_seniority_is_inexact_only_where_the_days_depend_on_it(
    tiers: bool, exact: bool
) -> None:
    """Without the seniority, the default days; exact only if no tier differs."""
    rules = _RULES if tiers else _RULES.model_copy(update={"entitlement_tiers": ()})
    account = accrue_month(LeaveAccount(), rules, _facts(seniority_months=None))

    ferie = next(b for b in account.balances if b.bucket is LeaveBucket.FERIE)
    assert (ferie.accrued_twelfths, ferie.exact) == (Decimal(20), exact)


def test_a_tier_in_force_later_does_not_count_yet() -> None:
    """A tier of 30 days from 2027: a January 2026 month accrues 21."""
    later = LeaveEntitlementTier(
        service_months_min=0, annual_days=Decimal(30), valid_from=date(2027, 1, 1)
    )
    rules = _RULES.model_copy(
        update={"entitlement_tiers": (*_RULES.entitlement_tiers, later)}
    )
    account = accrue_month(LeaveAccount(), rules, _facts())

    ferie = next(b for b in account.balances if b.bucket is LeaveBucket.FERIE)
    assert ferie.accrued_twelfths == Decimal(21)


_ENTRY = (
    RampStep(service_months_min=0, share=Decimal(0)),
    RampStep(service_months_min=5, share=Decimal("0.5")),
    RampStep(service_months_min=11, share=Decimal("0.75")),
    RampStep(service_months_min=18, share=Decimal(1)),
)


@pytest.mark.parametrize(
    ("hired", "hours", "exact"),
    [
        (date(2025, 9, 1), Decimal(0), True),
        (date(2025, 8, 1), Decimal(36), True),
        (date(2025, 2, 1), Decimal(54), True),
        (date(2024, 8, 1), Decimal(54), True),
        (date(2024, 7, 1), Decimal(72), True),
        (None, Decimal(0), False),
    ],
)
def test_entry_ramp_of_the_entry_pay(
    hired: date | None, hours: Decimal, exact: bool
) -> None:
    """Studi art. 91 c.4: 50% from month 6, 75% from 12 to 18, then 100%.

    On 31 January 2026 the hires of September 2025, August 2025, February
    2025, August 2024 and July 2024 have 4, 5, 11, 17 and 18 months.
    """
    rol = _ROL.model_copy(update={"entry_ramp": _ENTRY})
    rules = _RULES.model_copy(update={"permits": (rol,)})
    account = accrue_month(
        LeaveAccount(), rules, _facts(hired_on=hired, entry_pay=True)
    )
    (balance,) = [b for b in account.balances if b.bucket is LeaveBucket.ROL]

    assert (balance.accrued_twelfths, balance.exact) == (hours, exact)


def test_without_the_entry_pay_the_new_hire_ramp_applies() -> None:
    """A hire of July 2024 on the ordinary pay: the 2011 ramp, nothing yet."""
    rol = _ROL.model_copy(update={"entry_ramp": _ENTRY})
    rules = _RULES.model_copy(update={"permits": (rol,)})
    account = accrue_month(LeaveAccount(), rules, _facts(hired_on=date(2024, 7, 1)))
    (balance,) = [b for b in account.balances if b.bucket is LeaveBucket.ROL]

    assert balance.accrued_twelfths == Decimal(0)


def test_entry_ramp_starts_at_zero() -> None:
    """The steps of an entry ramp start at 0 months, in order."""
    steps = (RampStep(service_months_min=1, share=Decimal(1)),)
    with pytest.raises(ValidationError):
        PermitRules(
            bucket=LeaveBucket.ROL,
            annual_hours=(PermitHours(hours=Decimal(40)),),
            entry_ramp=steps,
        )


@pytest.mark.parametrize(
    ("half", "hours"),
    [(False, Decimal(0)), (True, Decimal(36)), (None, Decimal(0))],
)
def test_apprentice_shares_replace_the_ramp(half: bool | None, hours: Decimal) -> None:
    """Commercio art. 53: none in the first half, 50% of 72 in the second.

    A worker who is no apprentice (``None``) keeps the ramp of 2011: hired
    in July 2024, nothing yet.
    """
    rol = _ROL.model_copy(update={"apprentice_shares": (Decimal(0), Decimal("0.5"))})
    rules = _RULES.model_copy(update={"permits": (rol,)})
    facts = _facts(hired_on=date(2024, 7, 1), apprentice_half=half)
    account = accrue_month(LeaveAccount(), rules, facts)
    (balance,) = [b for b in account.balances if b.bucket is LeaveBucket.ROL]

    assert (balance.accrued_twelfths, balance.exact) == (hours, True)


@pytest.mark.parametrize(
    ("shares", "hours"), [(True, Decimal(72)), (False, Decimal(0))]
)
def test_the_hours_are_whole_once_the_apprenticeship_is_over(
    shares: bool, hours: Decimal
) -> None:
    """Commercio art. 53: 100% from the end, not the 2011 ramp again."""
    update = {"apprentice_shares": (Decimal(0), Decimal("0.5"))} if shares else {}
    rules = _RULES.model_copy(update={"permits": (_ROL.model_copy(update=update),)})
    facts = _facts(hired_on=date(2024, 7, 1), apprenticeship_over=True)
    account = accrue_month(LeaveAccount(), rules, facts)
    (balance,) = [b for b in account.balances if b.bucket is LeaveBucket.ROL]

    assert (balance.accrued_twelfths, balance.exact) == (hours, True)


def test_apprentice_shares_are_shares() -> None:
    """Each share is between 0 and 1."""
    with pytest.raises(ValidationError):
        PermitRules(
            bucket=LeaveBucket.ROL,
            annual_hours=(PermitHours(hours=Decimal(40)),),
            apprentice_shares=(Decimal(0), Decimal(2)),
        )


def test_month_service_counts_the_working_days_of_a_six_day_week() -> None:
    """Hired 10 March, 12 and 15 March suspended: 18 days Monday to Saturday.

    10-31 March has 19 days from Monday to Saturday (Sundays 15, 22, 29
    left out); the suspended Thursday 12 takes one more, Sunday 15 none.
    """
    service = month_service(
        2026,
        3,
        EmploymentPeriod(date(2026, 3, 10), date(2026, 12, 31)),
        frozenset({date(2026, 3, 12), date(2026, 3, 15)}),
        known=True,
    )

    assert (service.served, service.working) == (20, 18)
    # 16 days from Monday to Friday, less Thursday 12, of the 22 of March.
    assert (service.weekdays, service.month_weekdays) == (15, 22)


@pytest.mark.parametrize(
    ("working", "twelfths"),
    [(13, Decimal("10.5")), (26, Decimal(21)), (27, Decimal(21)), (0, Decimal(0))],
)
def test_twenty_sixths_credit_the_working_days(working: int, twelfths: Decimal) -> None:
    """A fraction credits working days over 26 of a twelfth, at most one."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        entitlement_tiers=(
            LeaveEntitlementTier(service_months_min=120, annual_days=Decimal(21)),
        ),
        ferie_accrual=FerieAccrual(month_credit=MonthCredit.TWENTY_SIXTHS),
    )
    service = MonthService(served=20, days=31, working=working)
    account = accrue_month(LeaveAccount(), rules, _facts(service=service))

    assert [(b.accrued_twelfths, b.exact) for b in account.balances] == [
        (twelfths, True)
    ]
    assert not MonthCredit.TWENTY_SIXTHS.credits(31, 31)


@pytest.mark.parametrize(
    ("ratio", "twelfths"),
    [(None, Decimal(120)), (Decimal("0.5"), Decimal(60))],
    ids=["hours-not-stated", "half-time"],
)
def test_the_patron_day_credits_the_year_at_once(
    ratio: Decimal | None, twelfths: Decimal
) -> None:
    """10 hours x 12 twelfths = 120, half of it at half time."""
    permit = PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(10)),),
        patron_day=True,
    )
    rules = _RULES.model_copy(update={"permits": (permit,)})
    facts = _facts(patron=PatronDay(date(2026, 1, 20)), part_time_ratio=ratio)

    account = accrue_month(LeaveAccount(), rules, facts)

    found = account.balance(LeaveBucket.ROL, 2026)
    assert (found.accrued_twelfths, found.exact) == (twelfths, True)
