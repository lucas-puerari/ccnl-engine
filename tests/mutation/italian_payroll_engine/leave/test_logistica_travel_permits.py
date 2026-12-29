"""The leave ledger of the Logistica Confetra travelling staff.

Testo unico 2025 (signed renewal of 6 December 2024): 22 days of ferie a
year (art. 24 c. 1, p. 45), a twelfth a month of more than 15 days (c. 2),
rounded up to the half day in the year of termination (c. 3); 4.5 days of
paid permits a year (art. 11 c. 11, p. 32); 10 hours of paid permits on the
patron day for an employer that replaced that holiday (art. 60 c. 7,
p. 85), not taken by 31 December and paid at the pay then in force (art. 9
c. 14, p. 28); daily pay the monthly pay over 22, hourly over 168 (art. 61
c. 3, p. 86).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employer.option.models import PATRON_PERMITS
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_SLUG = "logistica-trasporto-confetra-viaggiante"
_DAYS = LeaveBucket.GIORNATE_PERMESSO
_PATRON = LeaveBucket.PATRONO
_FERIE = LeaveBucket.FERIE
_EX = LeaveBucket.EX_FESTIVITA
_PERMITS = {PATRON_PERMITS: "permits"}


def _run(
    month: int,
    *balances: LeaveBalance,
    options: dict[str, str] | None = None,
    patron: str | None = "09-19",
    hired: date = date(2025, 1, 1),
    ended: date | None = None,
    part_time: int | None = None,
    events: tuple[object, ...] = (),
    year: int = 2026,
    legacy: bool | None = None,
) -> PeriodResult:
    opening = PeriodState.zero()
    opening = replace(
        opening, accrual=replace(opening.accrual, leave=LeaveAccount(balances))
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50),
                patron_saint_day=patron,
                inps_sector=TaxSector.INDUSTRIA,
                options=options or {},
                legacy_section_applicable=legacy,
            ),
            period_id=PeriodId(year, month),
            payment_date=date(year, month, 27),
            ccnl_id=_SLUG,
            level_code="C3",
            category=WorkerCategory.OPERAIO,
            opening_state=opening,
            roles=frozenset(),
            employment_period=EmploymentPeriod(hired, ended),
            weekly_hours=None if part_time is None else WeeklyHours(Decimal(part_time)),
            full_time_weekly_hours=None
            if part_time is None
            else WeeklyHours(Decimal(39)),
            events=events,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _balances(result: PeriodResult) -> dict[tuple[LeaveBucket, int], LeaveBalance]:
    return {(b.bucket, b.year): b for b in result.closing_state.accrual.leave.balances}


def _paid(result: PeriodResult) -> dict[str, tuple[Decimal, Decimal]]:
    return {
        i.item_id.removeprefix("leave_").rsplit("_", 1)[0]: (i.quantity, i.amount)
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


def _decision(result: PeriodResult, capability: str) -> tuple[str, str, Decimal]:
    (decision,) = [d for d in result.decisions if d.capability == capability]
    pay = decision.inputs.get("monthly_pay", "0")
    return decision.status.value, decision.reason_code, Decimal(pay)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize("options", [{}, {PATRON_PERMITS: "holiday"}])
def test_a_month_accrues_the_ferie_and_the_permit_days_not_the_patron(
    options: dict[str, str],
) -> None:
    """A whole month: a twelfth of 22 ferie and of 4.5 days; the holiday kept."""
    balances = _balances(_run(9, options=options))

    assert balances[_FERIE, 2026].accrued_twelfths == Decimal(22)
    assert balances[_DAYS, 2026].accrued_twelfths == Decimal("4.5")
    assert balances[_DAYS, 2026].exact
    assert balances[_EX, 2026].accrued_twelfths == Decimal(32)
    assert (_PATRON, 2026) not in balances


def test_a_month_of_fifteen_days_accrues_nothing() -> None:
    """Art. 24 c. 2: a fraction of up to 15 days does not count."""
    balances = _balances(_run(3, hired=date(2026, 3, 17)))

    assert balances[_DAYS, 2026].accrued_twelfths == Decimal(0)
    assert balances[_DAYS, 2026].exact
    more = _balances(_run(3, hired=date(2026, 3, 16)))
    assert more[_DAYS, 2026].accrued_twelfths == Decimal("4.5")


def test_a_part_time_keeps_the_whole_days() -> None:
    """A part time accrues the 4.5 days whole and the patron hours in proportion."""
    september = _run(9, options=_PERMITS, part_time=26)
    balances = _balances(september)

    assert balances[_DAYS, 2026].accrued_twelfths == Decimal("4.5")
    assert balances[_EX, 2026].accrued_twelfths == Decimal(32) * Decimal(26) / Decimal(
        39
    )
    assert balances[_PATRON, 2026].accrued_twelfths == Decimal(80)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_patron_day_accrues_the_ten_hours_at_once() -> None:
    """The month of the patron day credits a whole year of 10 hours."""
    balances = _balances(_run(9, options=_PERMITS))

    assert balances[_PATRON, 2026].accrued_twelfths == Decimal(120)
    assert balances[_PATRON, 2026].exact


@pytest.mark.parametrize(
    ("month", "patron", "hired", "ended"),
    [
        (8, "09-19", date(2025, 1, 1), None),
        (9, "09-19", date(2026, 9, 20), None),
        (9, "09-19", date(2025, 1, 1), date(2026, 9, 18)),
    ],
    ids=["other-month", "hired-after", "gone-before"],
)
def test_no_patron_hours_off_the_day_within_the_employment(
    month: int, patron: str, hired: date, ended: date | None
) -> None:
    """Another month, or a patron day outside the employment, accrues nothing."""
    result = _run(month, options=_PERMITS, patron=patron, hired=hired, ended=ended)

    balance = _balances(result)[_PATRON, 2026]
    assert balance.accrued_twelfths == Decimal(0)
    assert balance.exact


def test_the_patron_hours_on_the_day_of_the_hire_and_of_the_end() -> None:
    """The first and the last day of the employment are within it."""
    hired = _run(9, options=_PERMITS, hired=date(2026, 9, 19))
    ended = _run(9, options=_PERMITS, ended=date(2026, 9, 19))

    assert _balances(hired)[_PATRON, 2026].accrued_twelfths == Decimal(120)
    assert _paid(ended)["patrono"][0] == Decimal(10)


def test_an_unstated_patron_day_accrues_nothing_inexactly() -> None:
    """With the permits chosen and no patron day, the balance is not exact."""
    balance = _balances(_run(9, options=_PERMITS, patron=None))[_PATRON, 2026]

    assert balance.accrued_twelfths == Decimal(0)
    assert not balance.exact


def test_a_patron_of_29_february_accrues_in_a_common_year() -> None:
    """The patron of 29 February accrues on 28 February of 2026."""
    result = _run(2, options=_PERMITS, patron="02-29", hired=date(2026, 2, 28))

    assert _balances(result)[_PATRON, 2026].accrued_twelfths == Decimal(120)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_december_pays_the_days_and_hours_left_of_the_year() -> None:
    """The 4.5 days and the patron hours not taken lapse with the December pay."""
    days = LeaveBalance(_DAYS, 2026, Decimal("49.5"), Decimal(12))
    hours = LeaveBalance(_PATRON, 2026, Decimal(120), Decimal(48))
    old = LeaveBalance(_DAYS, 2025, Decimal(54), Decimal(54))
    ex = LeaveBalance(_EX, 2026, Decimal(352), Decimal(240))
    december = _run(12, ex, old, days, hours, options=_PERMITS)

    status, reason, pay = _decision(december, "leave")
    assert (status, reason) == ("final", "residual_leave_paid")
    paid = _paid(december)
    assert paid["giornate_permesso"] == (
        Decimal("3.5"),
        money(Decimal("3.5") * pay / 22),
    )
    assert paid["patrono"] == (Decimal(6), money(6 * pay / Decimal(168)))
    assert paid["ex_festivita"] == (Decimal(12), money(12 * pay / Decimal(168)))
    balances = _balances(december)
    assert balances[_DAYS, 2026].settled
    assert balances[_PATRON, 2026].settled
    assert not balances[_FERIE, 2026].settled


def test_no_payout_before_december() -> None:
    """November pays no permit left."""
    days = LeaveBalance(_DAYS, 2026, Decimal(45), Decimal(0))
    november = _run(11, days)

    assert not _paid(november)
    assert not _balances(november)[_DAYS, 2026].settled


def test_the_days_taken_in_january_come_from_the_new_year() -> None:
    """The year of 2026 paid in December leaves 2027 to the days taken."""
    paid = LeaveBalance(_DAYS, 2026, Decimal(54), Decimal(12), settled=True)
    taken = LeaveTakenEvent(date(2027, 1, 12), _DAYS, Decimal(1))
    january = _run(1, paid, events=(taken,), year=2027)

    balance = _balances(january)[_DAYS, 2027]
    assert balance.accrued_twelfths == Decimal("4.5")
    assert balance.taken_twelfths == Decimal(12)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_closing_run_pays_ferie_rounded_days_and_hours() -> None:
    """Gone on 31 October: 10 months of ferie, 18.33 rounded up to 18.5 days."""
    ferie = LeaveBalance(_FERIE, 2026, Decimal(198), Decimal(60))
    days = LeaveBalance(_DAYS, 2026, Decimal("40.5"), Decimal(0))
    hours = LeaveBalance(_PATRON, 2026, Decimal(120), Decimal(0))
    october = _run(10, ferie, days, hours, options=_PERMITS, ended=date(2026, 10, 31))

    status, reason, pay = _decision(october, "termination_residual_leave")
    assert (status, reason) == ("final", "residual_leave_paid")
    paid = _paid(october)
    assert paid["ferie"] == (Decimal("13.5"), money(Decimal("13.5") * pay / 22))
    assert paid["giornate_permesso"] == (
        Decimal("3.75"),
        money(Decimal("3.75") * pay / 22),
    )
    assert paid["patrono"] == (Decimal(10), money(10 * pay / Decimal(168)))
    assert all(b.settled for b in _balances(october).values())


def test_section_two_pays_the_ferie_left_at_a_twenty_second() -> None:
    """Art. 73 c. 5 sets the day at 1/26: the higher 1/22 of art. 61 is kept.

    The 13.5 days left are paid the same by a firm of either section.
    """
    ferie = LeaveBalance(_FERIE, 2026, Decimal(198), Decimal(60))
    gone = date(2026, 10, 31)
    one, two = (_run(10, ferie, ended=gone, legacy=x) for x in (False, True))
    pay = _decision(two, "termination_residual_leave")[2]

    assert _paid(two)["ferie"] == (Decimal("13.5"), money(Decimal("13.5") * pay / 22))
    assert _paid(two)["ferie"] == _paid(one)["ferie"]


def test_section_two_cannot_replace_the_patron_with_permits() -> None:
    """The faculty of art. 60 c. 7 is of Sezione prima; art. 71 has none."""
    assert (_PATRON, 2026) in _balances(_run(9, options=_PERMITS, legacy=False))
    kept = _run(9, options={PATRON_PERMITS: "holiday"}, legacy=True)
    assert (_PATRON, 2026) not in _balances(kept)
    with pytest.raises(InvalidInputError, match="the section in force alone"):
        _run(9, options=_PERMITS, legacy=True)


def test_each_year_of_ferie_rounds_on_its_own() -> None:
    """A half day left of 2025 stays; June alone accrues 1.83, rounded to 2."""
    ferie = LeaveBalance(_FERIE, 2025, Decimal(264), Decimal(258))
    june = _run(6, ferie, ended=date(2026, 6, 30))

    assert _paid(june)["ferie"][0] == Decimal("2.5")
