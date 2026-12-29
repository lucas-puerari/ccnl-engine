"""The run pays the days of leave at the hours of the months they matured in.

Logistica art. 56 c. 22 (testo unico of 25 September 2025, p. 71).  Staff of
level 3 in November 2026: 1,946.84 a month at full time, 88.492727 a day (over
22); at 20 hours of 40, 973.42.  The balances of the opening state are stated
in days that matured at full time, unless the test says otherwise.  Drivers of
level B3 in December: 2,010.37, 91.380455 a day.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.services import leave_terms
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_FERIE = LeaveBucket.FERIE
_BANK = LeaveBucket.BANCA_ORE
_STAFF = "logistica-trasporto-confetra"
_DRIVERS = "logistica-trasporto-confetra-viaggiante"
_FULL = WeeklyHours(Decimal(40))
_HALF = WeeklyHours(Decimal(20))
_NOVEMBER = PeriodId(2026, 11)
_ENDED = date(2026, 11, 30)


def _days(
    year: int, days: str, held: str | None, bucket: LeaveBucket = _FERIE
) -> LeaveBalance:
    return LeaveBalance(
        bucket,
        year,
        Decimal(days) * 12,
        Decimal(0),
        hours_twelfths=None if held is None else Decimal(held) * 12,
    )


def _run(
    account: LeaveAccount,
    weekly: WeeklyHours,
    *taken: LeaveTakenEvent,
    ccnl_id: str = _STAFF,
    period: PeriodId = _NOVEMBER,
    segments: tuple[MonthSegment, ...] = (),
    ended_on: date | None = None,
) -> PeriodResult:
    opening = PeriodState.zero()
    kind = RunKind.REGULAR if ended_on is None else RunKind.TERMINATION
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=period,
            payment_date=date(period.year, period.month, 28),
            run=PayrollRun(kind, period.month, period.year),
            ccnl_id=ccnl_id,
            level_code="3" if ccnl_id == _STAFF else "B3",
            opening_state=replace(
                opening, accrual=replace(opening.accrual, leave=account)
            ),
            events=taken,
            roles=frozenset(),
            weekly_hours=weekly,
            full_time_weekly_hours=_FULL,
            month_segments=segments,
            employment_period=EmploymentPeriod(date(2020, 1, 1), ended_on),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]


def _five(day: int) -> LeaveTakenEvent:
    return LeaveTakenEvent(date(2026, 11, day), _FERIE, Decimal(5))


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


def test_the_days_taken_at_half_time() -> None:
    """Five full-time days of 2025: the month pays 2.5, 2.5 x 88.492727 more."""
    result = _run(LeaveAccount((_days(2025, "10", "10"),)), _HALF, _five(10))

    assert _paid(result, "leave_hours") == [Decimal("221.23")]


@pytest.mark.parametrize(("day", "paid"), [(10, []), (20, [Decimal("221.23")])])
def test_the_hours_in_force_on_the_day(day: int, paid: list[Decimal]) -> None:
    """Half time from 16 November: paid whole on the 10th, by half on the 20th.

    On the 20th the month pays 2.5 of the five days: 2.5 x 88.492727 more.
    """
    segments = (
        MonthSegment(date(2026, 11, 1), "3", _FULL),
        MonthSegment(date(2026, 11, 16), "3", _HALF),
    )
    account = LeaveAccount((_days(2025, "10", "10"),))
    result = _run(account, _HALF, _five(day), segments=segments)

    assert _paid(result, "leave_hours") == paid


def test_the_days_left_at_the_end() -> None:
    """Ten days, five of them taken in the month the employment ends.

    Five taken, 221.23 more; five left, worth 10 half-time days of 44.246364.
    """
    account = LeaveAccount((_days(2025, "10", "10"),))
    result = _run(account, _HALF, _five(10), ended_on=_ENDED)

    assert _paid(result, "leave_hours") == [Decimal("221.23")]
    assert _paid(result, "leave_ferie") == [Decimal("442.46")]


@pytest.mark.parametrize(("year", "paid"), [(2026, "442.46"), (2025, "884.93")])
def test_the_days_of_the_year_matured_at_half_time(year: int, paid: str) -> None:
    """Ten days, half time when they matured, full time at the end.

    Five days of pay for those of the year ("nel relativo anno solare"), ten
    at the pay in force for those of the year before.
    """
    result = _run(LeaveAccount((_days(year, "10", "5"),)), _FULL, ended_on=_ENDED)

    assert _paid(result, "leave_ferie") == [Decimal(paid)]


def test_the_notice_of_days_without_their_hours() -> None:
    """A balance that does not say its hours: named when paid, not when kept."""
    account = LeaveAccount((_days(2025, "10", None),))

    assert "leave_hours_unstated" in _codes(_run(account, _HALF, _five(10)))
    assert "leave_hours_unstated" in _codes(_run(account, _HALF, ended_on=_ENDED))
    assert "leave_hours_unstated" not in _codes(_run(account, _HALF))


def _december(known: bool) -> PeriodResult:
    left = _days(2026, "4.125", "4.125", LeaveBucket.GIORNATE_PERMESSO)
    account = LeaveAccount((left,), known=known)
    december = PeriodId(2026, 12)
    return _run(account, _HALF, ccnl_id=_DRIVERS, period=december)


def test_the_days_paid_at_the_deadline() -> None:
    """Eleven months at full time and December at half: 4.125 + 0.1875 days.

    4.3125 of a full-time day: 4.3125 x 91.380455 = 394.08.
    """
    assert _paid(_december(known=True), "leave_giornate") == [Decimal("394.08")]


def test_an_unknown_history_is_said_at_the_deadline() -> None:
    """Leave of a previous provider not stated: the run says it."""
    assert "leave_history_unknown" in _codes(_december(known=False))
    assert "leave_history_unknown" not in _codes(_december(known=True))


def test_the_banked_hours_paid_are_closed() -> None:
    """Eight hours of 2025, in May at the pay of 31 December (art. 13 c. 9).

    1,878.05 and the EPA of 30.00 over 168: 11.357440 an hour, 90.86.  The
    account after the run holds no banked hour to pay again.
    """
    account = LeaveAccount((_days(2025, "8", None, _BANK),))
    result = _run(account, _FULL, period=PeriodId(2026, 5))

    assert _paid(result, "leave_banca_ore") == [Decimal("90.86")]
    assert result.closing_state.accrual.leave.balance(_BANK, 2025).settled


def _terms(ccnl: CCNL, level: str, roles: frozenset[str]) -> LeaveTerms:
    request = SimpleNamespace(
        roles=roles, level_code=level, weekly_hours=_HALF, full_time_weekly_hours=_FULL
    )
    contract = SimpleNamespace(
        ccnl=ccnl, tctx=SimpleNamespace(competence=date(2026, 11, 1))
    )
    return leave_terms(
        cast("RunContext", SimpleNamespace(contract=contract, request=request))
    )


def test_the_terms_of_a_ccnl_without_rules_or_ruleset() -> None:
    """No leave rules; the ruleset is the CCNL and the year of the run."""
    ccnl = load_ccnl(_STAFF).model_copy(update={"work_rules": None, "ruleset": None})

    assert _terms(ccnl, "3", frozenset()) == LeaveTerms(
        None, f"ccnl/{_STAFF}", "2026", Decimal("0.5"), frozenset()
    )


@pytest.mark.parametrize(
    ("ccnl_id", "role", "paid"),
    [
        ("studi-professionali-confprofessioni", "lavoro_intermittente", True),
        ("studi-professionali-confprofessioni", "other", False),
        (_STAFF, "lavoro_intermittente", False),
    ],
)
def test_the_leave_of_an_intermittent_worker_is_in_the_hours(
    ccnl_id: str, role: str, *, paid: bool
) -> None:
    """Only with the role, and in a CCNL that pays the hours with the leave."""
    terms = _terms(load_ccnl(ccnl_id), "3", frozenset({role}))

    assert terms.with_hours is paid


@pytest.mark.parametrize(
    ("level", "apart"),
    [("5", frozenset()), ("1", frozenset({LeaveBucket.GIORNATE_PERMESSO}))],
)
def test_the_day_permits_of_a_worker_paid_by_the_percentage(
    level: str, apart: frozenset[LeaveBucket]
) -> None:
    """Pubblici esercizi: an extra of level 5 has the all-inclusive rate instead.

    The table of the extra names the levels from 4 to 7: at level 1 the
    percentage pays, and the day permits are paid apart.
    """
    fipe = load_ccnl("pubblici-esercizi-fipe-angem")
    terms = _terms(fipe, level, frozenset({"percentualista", "extra"}))

    assert terms.by_event == apart
