"""Logistica art. 56 c. 22: leave at the hours of the months it matured in.

Testo unico of 25 September 2025 (PDF 99d743d09249), p. 71: on a passage from
part time to full time or back, "nel relativo anno solare i ratei di
retribuzione globale mensili relativi a tutti gli istituti contrattuali e
legali sono calcolati in misura proporzionale all'effettiva durata della
prestazione lavorativa nei due distinti periodi".

The ferie are 22 days at any hours, a day the month over 22.  Six months at
full time and six at 20 hours of 40 are 11 + 11 x 0.5 = 16.5 full days, in
either order.  Staff, level 3, 1,946.84 a month: 1,460.13.  Before the rule the
22 days took the pay in force at the end: 973.42 to who ended at half time,
1,946.84 to who ended at full time.  The worker who passes to more hours loses
by the clause: it is written for both passages ("e viceversa").

Read on the year alone ("nel relativo anno solare"): the days of an earlier
year are never worth less than the pay in force.  Five days of 2026 matured at
half time and taken at full time in 2027 are paid whole; read without that
limit they would lose 2.5 days, 224.64.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import EmployerProfile, PeriodResult
    from italian_payroll_engine.balance.models import PeriodState

_STAFF = "logistica-trasporto-confetra"
_DRIVERS = "logistica-trasporto-confetra-viaggiante"
_HIRED = date(2026, 1, 1)
_FERIE = LeaveBucket.FERIE


def _worker(ccnl_id: str, hours: int) -> Employment:
    return Employment(
        ccnl_id=ccnl_id,
        level_code="3" if ccnl_id == _STAFF else "B3",
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_HIRED, None),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        pension_fund=NoPensionFund(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )


def _run(
    run: PayrollRun,
    employment: Employment,
    opening: PeriodState,
    *events: LeaveTakenEvent,
    employer: EmployerProfile = EMPLOYER,
) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 28),
            employment=employment,
            employer=employer,
            facts=PeriodFacts(events=events),
            opening_state=opening,
        )
    )


@cache
def _state(ccnl_id: str, months: int, first: int, then: int) -> PeriodState:
    """Return the state after ``months`` of 2026, the hours changed on 1 July.

    Returns:
        The closing state of the last month.
    """
    if months == 0:
        state = fresh_tax_year(2026)
        return replace(state, accrual=replace(state.accrual, leave=LeaveAccount()))
    worker = _worker(ccnl_id, first if months < 7 else then)
    before = _state(ccnl_id, months - 1, first, then)
    return _run(PayrollRun.regular(2026, months), worker, before).closing_state


def _paid(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]


def _end(ccnl_id: str, first: int, then: int) -> PeriodResult:
    """Run the end of the employment on 31 December, no ferie taken.

    Returns:
        The termination run.
    """
    ended = replace(
        _worker(ccnl_id, then),
        employment_period=EmploymentPeriod(
            _HIRED, date(2026, 12, 31), TerminationCause.MUTUAL_AGREEMENT
        ),
    )
    run = PayrollRun(run_kind=RunKind.TERMINATION, month=12, year=2026)
    return _run(run, ended, _state(ccnl_id, 12, first, then))


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_ferie_paid_at_the_end() -> None:
    """16.5 days at 1,946.84 / 22, in both directions; whole years unchanged."""
    assert _paid(_end(_STAFF, 40, 20), "leave_ferie") == [Decimal("1460.13")]
    assert _paid(_end(_STAFF, 20, 40), "leave_ferie") == [Decimal("1460.13")]
    assert _paid(_end(_STAFF, 40, 40), "leave_ferie") == [Decimal("1946.84")]
    assert _paid(_end(_STAFF, 20, 20), "leave_ferie") == [Decimal("973.42")]


def _november(
    first: int, then: int, employer: EmployerProfile = EMPLOYER
) -> PeriodResult:
    taken = LeaveTakenEvent(date(2026, 11, 10), _FERIE, Decimal(5))
    state = _state(_STAFF, 10, first, then)
    run = PayrollRun.regular(2026, 11)
    return _run(run, _worker(_STAFF, then), state, taken, employer=employer)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_ferie_taken() -> None:
    """November uses five of the eleven days accrued before July first.

    At 1,946.84 / 22, the difference is 2.5 full-time days either way.
    Nothing on a year at the same hours.
    """
    assert _paid(_november(40, 20), "leave_hours") == [Decimal("221.23")]
    assert _paid(_november(20, 40), "leave_hours") == [Decimal("-221.23")]
    assert _paid(_november(20, 20), "leave_hours") == []


def test_the_difference_is_pay() -> None:
    """It adds to the gross, and it is in the TFR base."""
    plain = _run(
        PayrollRun.regular(2026, 11),
        _worker(_STAFF, 20),
        _state(_STAFF, 10, 40, 20),
    )
    more = _november(40, 20)

    assert more.period_gross - plain.period_gross == Decimal("221.23")
    (without,) = (d for d in plain.decisions if d.reason_code == "accrued")
    (with_it,) = (d for d in more.decisions if d.reason_code == "accrued")
    assert Decimal(with_it.inputs["base"]) - Decimal(without.inputs["base"]) == Decimal(
        "221.23"
    )


def test_the_element_of_an_omitted_fund_stays_out_of_the_tfr() -> None:
    """Artisan firm, 30.00 for the EBNA "escluso il TFR" (art. 1, p. 104).

    At half time 15.00 in the month, 0.68 for 1 November on a Sunday and 2.5
    x 30.00 / 22 = 3.41 in the difference of the days taken: 19.09, and none of
    it in the TFR base.
    """

    def november(*funds: str) -> PeriodResult:
        firm = replace(
            EMPLOYER, subsector="artigianato", contractual_funds=frozenset(funds)
        )
        return _november(40, 20, firm)

    outside, inside = november("sanarti"), november("sanarti", "ebna")
    bases = {
        Decimal(d.inputs["base"])
        for result in (outside, inside)
        for d in result.decisions
        if d.reason_code == "accrued"
    }

    assert outside.period_gross - inside.period_gross == Decimal("19.09")
    assert max(bases) - min(bases) <= Decimal("0.01")


def test_the_ferie_of_an_earlier_year() -> None:
    """Five days of 2026 taken in January 2027, whose month matures 1.8333.

    Matured at full time and taken at half: 2.5 days more on the 1,976.84 of
    2027, 2.5 x 1,976.84 / 22 = 224.64. Matured at half time and
    taken at full time: the pay in force, whole.
    """

    def january(matured: str, hours: int) -> list[Decimal]:
        balance = LeaveBalance(
            _FERIE, 2026, Decimal(60), Decimal(0), hours_twelfths=Decimal(matured)
        )
        state = fresh_tax_year(2027)
        account = LeaveAccount((balance,))
        state = replace(state, accrual=replace(state.accrual, leave=account))
        taken = LeaveTakenEvent(date(2027, 1, 11), _FERIE, Decimal(5))
        run = PayrollRun.regular(2027, 1)
        worker = replace(_worker(_STAFF, hours), tfr_fund=no_tfr_fund(2027))
        return _paid(_run(run, worker, state, taken), "leave_hours")

    assert january("60", 20) == [Decimal("224.64")]
    assert january("30", 40) == []


def test_a_balance_without_its_hours_takes_the_pay_in_force() -> None:
    """An import that does not say at which hours the days matured."""
    balance = LeaveBalance(_FERIE, 2026, Decimal(264), Decimal(0))
    state = _state(_STAFF, 12, 40, 20)
    account = LeaveAccount((balance,))
    state = replace(state, accrual=replace(state.accrual, leave=account))
    ended = replace(
        _worker(_STAFF, 20),
        employment_period=EmploymentPeriod(
            _HIRED, date(2026, 12, 31), TerminationCause.MUTUAL_AGREEMENT
        ),
    )
    run = PayrollRun(run_kind=RunKind.TERMINATION, month=12, year=2026)
    result = _run(run, ended, state)

    assert _paid(result, "leave_ferie") == [Decimal("973.42")]
    (notice,) = (i for i in result.issues if i.code == "leave_hours_unstated")
    assert notice.blocks is False


def test_the_notice_keeps_the_main_conditions() -> None:
    """Ten imported days at current hours, no hours supplement."""
    balance = LeaveBalance(_FERIE, 2025, Decimal(264), Decimal(0))
    taken = LeaveTakenEvent(date(2026, 7, 13), _FERIE, Decimal(10))

    def messages(first: int, then: int) -> list[str]:
        state = _state(_STAFF, 6, first, then)
        account = state.accrual.leave.with_balances(balance)
        state = replace(state, accrual=replace(state.accrual, leave=account))
        result = _run(PayrollRun.regular(2026, 7), _worker(_STAFF, then), state, taken)
        assert _paid(result, "leave_hours") == []
        return [i.message for i in result.issues if i.code == "leave_hours_unstated"]

    expected = (
        "the balance of ferie 2025 does not say at which hours its days matured: "
        "they are worth the pay in force; state LeaveBalance.hours_twelfths "
        "if the hours were others"
    )
    assert messages(40, 40) == []
    assert messages(20, 40) == [expected]
    assert messages(20, 20) == [expected]


def test_an_imported_year_beside_one_that_keeps_its_hours() -> None:
    """Eleven days of 2025 without their hours and the 22 of 2026.

    To half time: 11 x 973.42 / 22 = 486.71 at the pay in force and 1,460.13:
    1,946.84.  To full time: 973.42 and 1,460.13, 2,433.55.
    """

    def paid(first: int, then: int) -> list[Decimal]:
        old = LeaveBalance(_FERIE, 2025, Decimal(132), Decimal(0))
        state = _state(_STAFF, 12, first, then)
        account = state.accrual.leave.with_balances(old)
        state = replace(state, accrual=replace(state.accrual, leave=account))
        ended = replace(
            _worker(_STAFF, then),
            employment_period=EmploymentPeriod(
                _HIRED, date(2026, 12, 31), TerminationCause.MUTUAL_AGREEMENT
            ),
        )
        run = PayrollRun(run_kind=RunKind.TERMINATION, month=12, year=2026)
        return _paid(_run(run, ended, state), "leave_ferie")

    assert paid(40, 20) == [Decimal("1946.84")]
    assert paid(20, 40) == [Decimal("2433.55")]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_leave_a_driver_is_paid_at_the_end() -> None:
    """Driver B3, 2,010.37 a month, half the year at full time and half not.

    The ferie: 16.5 / 22 x 2,010.37 = 1,507.78 (1,005.19 a month at half time,
    whose double is a cent more: 1,507.79).  In December the year's permits
    are paid: 24 hours of ex festività at 1/168, 287.20, and the 4.5 days of
    art. 11 c. 11, worth 3.375: 3.375 x 91.380455 = 308.41, where the pay in
    force gave 205.61 or 411.21.
    """
    assert _paid(_end(_DRIVERS, 40, 20), "leave_ferie") == [Decimal("1507.79")]
    assert _paid(_end(_DRIVERS, 20, 40), "leave_ferie") == [Decimal("1507.78")]
    for first, then in ((40, 20), (20, 40)):
        december = _run(
            PayrollRun.regular(2026, 12),
            _worker(_DRIVERS, then),
            _state(_DRIVERS, 11, first, then),
        )
        assert _paid(december, "leave_ex_festivita") == [Decimal("287.20")]
        assert _paid(december, "leave_giornate_permesso") == [Decimal("308.41")]


def _change(ccnl_id: str, day: date) -> dict[str, PeriodResult]:
    half = EmploymentChange(day, weekly_hours=WeeklyHours(Decimal(20)))
    result = ENGINE.calculate_competence_year(
        year(_worker(ccnl_id, 40), changes=(half,))
    )
    return {r.run.run_id: r for r in result.period_results if r.run is not None}


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_extra_month_of_a_driver() -> None:
    """Half time from 1 July: a thirteenth of 6 full twelfths and 6 halves.

    2,020.37 a month with the EDR, 1,010.19 at half time: 1,010.19 x (6 x 2 +
    6) / 12 = 1,515.29.
    """
    whole = ENGINE.calculate_competence_year(year(_worker(_DRIVERS, 40)))
    (full,) = (
        r.period_gross
        for r in whole.period_results
        if r.run is not None and r.run.run_kind is RunKind.THIRTEENTH
    )
    (part,) = (
        r.period_gross
        for r in _change(_DRIVERS, date(2026, 7, 1)).values()
        if r.run is not None and r.run.run_kind is RunKind.THIRTEENTH
    )

    assert (full, part) == (Decimal("2020.37"), Decimal("1515.29"))


def test_a_change_inside_a_month() -> None:
    """Half time from 16 July: 15 / 31 + 16 / 31 x 0.5 = 0.741935 of the month.

    The seven months mature 7 x 22 / 12 = 12.8333 days, worth 11 + 1.8333 x
    0.741935 = 12.360215 full ones, and 20 + 40 / 12 x 0.741935 = 22.473118
    hours of ROL.
    """
    july = _change(_STAFF, date(2026, 7, 16))["2026-07-regular"]
    leave = july.closing_state.accrual.leave
    ferie, rol = (leave.balance(b, 2026) for b in (_FERIE, LeaveBucket.ROL))

    assert ferie.accrued.quantize(Decimal("0.0001")) == Decimal("12.8333")
    assert ferie.hours_twelfths is not None
    assert (ferie.hours_twelfths / 12).quantize(Decimal("0.000001")) == Decimal(
        "12.360215"
    )
    assert rol.accrued.quantize(Decimal("0.000001")) == Decimal("22.473118")
    assert rol.hours_twelfths is None
