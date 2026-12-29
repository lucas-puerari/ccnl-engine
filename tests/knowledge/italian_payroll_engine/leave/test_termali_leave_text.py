"""Terme Federterme arts. 18, 31, 32 and 35: ferie, rests and abolished festivities.

CCNL of 8 October 2024 (PDF 5032131e3e37):

- art. 31 I (p. 43): "4 settimane di calendario (pari a 160 ore)"; III:
  "tanti dodicesimi delle ferie per quanti sono i mesi di anzianità
  maturati"; VII: "Il periodo di servizio superiore a 15 giorni verrà
  considerato, a questo fine, come mese intero";
- art. 18 4) (p. 33): "64 ore annue [...] un dodicesimo dei riposi di cui al
  presente punto per ogni mese intero di servizio prestato", none "per i
  periodi di assenza [...] senza diritto a retribuzione fatta eccezione per i
  periodi di congedo per maternità, per paternità e di congedo parentale";
- art. 32 (p. 43): "per le residue 4 ex festività [...] a fronte della
  sussistenza del rapporto di lavoro con diritto alla retribuzione nelle
  suddette giornate, [...] corrispondenti giornate di riposo";
- art. 35 II b) (p. 45): the hours are worth the monthly pay over 173.33.

Level 5 hired in 2026 is paid 1,464.11: 940.47, 513.32 of contingenza, 10.32
of EDR.  In 2026 San Giuseppe is on 19 March, the Ascension on 14 May, Corpus
Domini on 4 June, Santi Pietro e Paolo on 29 June.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.events import (
    AbsenceEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.events import WorkEvent

_CCNL = "aziende-termali-federterme"
_FERIE, _ROL, _EX = LeaveBucket.FERIE, LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA


def _worker(hired: date, ended: date | None = None, *, week: int = 5) -> Employment:
    cause = None if ended is None else TerminationCause.RESIGNATION
    return Employment(
        ccnl_id=_CCNL,
        level_code="5",
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired, ended, ended_by=cause),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        full_time_week_days=week,
        pension_fund=NoPensionFund(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
    )


def _run(
    month: int, worker: Employment, opening: PeriodState, *events: WorkEvent
) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=worker,
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
            opening_state=opening,
        )
    )


def _opening() -> PeriodState:
    zero = fresh_tax_year(2026)
    return replace(zero, accrual=replace(zero.accrual, leave=LeaveAccount()))


@cache
def _state(hired: date, months: int) -> PeriodState:
    """Return the state after ``months`` of 2026 of a worker hired on ``hired``.

    Returns:
        The closing state.
    """
    if months < hired.month:
        return _opening()
    return _run(months, _worker(hired), _state(hired, months - 1)).closing_state


def _accrued(state: PeriodState) -> dict[LeaveBucket, Decimal]:
    return {b.bucket: b.accrued for b in state.accrual.leave.balances}


def _rest_of(accrued: dict[LeaveBucket, Decimal], months: int) -> Decimal:
    """Return the hours of rest of the month after ``months`` whole ones.

    Returns:
        The hours, to four decimals.
    """
    hours = accrued[_ROL] - Decimal(64) * months / 12
    return hours.quantize(Decimal("0.0001"))


@pytest.mark.census("aziende-termali-federterme")
def test_a_year_matures_the_leave_of_the_clauses() -> None:
    """20 days of 8 hours, 64 hours of rests and 32 for the four days."""
    assert _accrued(_state(date(2026, 1, 1), 12)) == {
        _FERIE: Decimal(20),
        _ROL: Decimal(64),
        _EX: Decimal(32),
    }


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("hired", "ferie", "rol", "ex"),
    [
        (date(2026, 5, 16), 8, 7, 2),
        (date(2026, 5, 17), 7, 7, 2),
        (date(2026, 5, 14), 8, 7, 3),
    ],
    ids=["sixteen-days", "fifteen-days", "hired-on-the-ascension"],
)
def test_a_hire_in_may_matures_by_each_rule(
    hired: date, ferie: int, rol: int, ex: int
) -> None:
    """Over 15 days for the ferie, whole months for the rests, days for the rest."""
    assert _accrued(_state(hired, 12)) == {
        _FERIE: Decimal(20) * ferie / 12,
        _ROL: Decimal(64) * rol / 12,
        _EX: Decimal(8 * ex),
    }


@pytest.mark.census("aziende-termali-federterme")
def test_leave_taken_keeps_the_pay_whole() -> None:
    """Art. 35 II a): one day of ferie, 8 hours of rests, 8 for San Giuseppe."""
    day = date(2026, 4, 8)
    events = (
        LeaveTakenEvent(day, _FERIE, Decimal(1)),
        LeaveTakenEvent(day, _ROL, Decimal(8)),
        LeaveTakenEvent(day, _EX, Decimal(8)),
    )
    result = _run(4, _worker(date(2026, 1, 1)), _state(date(2026, 1, 1), 3), *events)

    assert result.period_gross == Decimal("1464.11")
    assert {b.bucket: b.taken for b in result.leave_balances} == {
        _FERIE: Decimal(1),
        _ROL: Decimal(8),
        _EX: Decimal(8),
    }


@pytest.mark.census("aziende-termali-federterme")
def test_a_day_without_pay_loses_what_it_would_mature() -> None:
    """Unpaid on 19 March: one of 22 days of the rests, no San Giuseppe.

    64 / 12 x 21 / 22 = 5.0909 hours, not the 5.3333 of a whole month.
    """
    absence = AbsenceEvent(date(2026, 3, 19), Decimal(8), suspends_accrual=True)
    worker, before = _worker(date(2026, 1, 1)), _state(date(2026, 1, 1), 2)
    accrued = _accrued(_run(3, worker, before, absence).closing_state)

    assert (accrued[_FERIE], accrued[_EX]) == (Decimal(5), Decimal(0))
    assert _rest_of(accrued, 2) == Decimal("5.0909")


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("week", "hours"), [(5, 168), (6, 160)], ids=["five-days", "six-days"]
)
def test_a_month_without_pay_matures_no_rest(week: int, hours: int) -> None:
    """April 2026 has Easter Monday, and on six days the Saturday 25 April.

    21 days of 8 hours, or 24 of 6 hours and 40 minutes: all are absent.
    """
    absence = AbsenceEvent(
        date(2026, 4, 1),
        Decimal(hours),
        end_date=date(2026, 4, 30),
        suspends_accrual=False,
    )
    worker, before = _worker(date(2026, 1, 1), week=week), _state(date(2026, 1, 1), 3)

    assert _accrued(_run(4, worker, before, absence).closing_state)[_ROL] == Decimal(16)


@pytest.mark.census("aziende-termali-federterme")
def test_two_hours_without_pay_take_off_two_hours() -> None:
    """Two of the 176 hours of March: 64 / 12 x 174 / 176 = 5.2727."""
    absence = AbsenceEvent(date(2026, 3, 10), Decimal(2), suspends_accrual=False)
    worker, before = _worker(date(2026, 1, 1)), _state(date(2026, 1, 1), 2)
    accrued = _accrued(_run(3, worker, before, absence).closing_state)

    assert _rest_of(accrued, 2) == Decimal("5.2727")


@pytest.mark.census("aziende-termali-federterme")
def test_the_month_of_the_hire_gives_no_rest_with_an_absence_either() -> None:
    """Hired on 10 March and absent on the 12th: no whole month, no share of it."""
    hired = date(2026, 3, 10)
    absence = AbsenceEvent(date(2026, 3, 12), Decimal(8), suspends_accrual=False)
    accrued = _accrued(_run(3, _worker(hired), _opening(), absence).closing_state)

    assert accrued[_ROL] == Decimal(0)


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    "leave",
    [
        MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31)),
        PaternityLeaveEvent((date(2026, 3, 18), date(2026, 3, 19), date(2026, 3, 20))),
        ParentalLeaveEvent(
            date(2026, 3, 1),
            date(2026, 3, 31),
            date(2025, 6, 1),
            ParentalLeaveTaken(0, 0, 0),
        ),
    ],
    ids=["maternity", "paternity", "parental"],
)
def test_the_leaves_of_the_parents_mature_the_rests(leave: WorkEvent) -> None:
    """Point III spares the three of them: the twelfth and San Giuseppe stay."""
    worker, before = _worker(date(2026, 1, 1)), _state(date(2026, 1, 1), 2)
    accrued = _accrued(_run(3, worker, before, leave).closing_state)

    assert (accrued[_ROL], accrued[_EX]) == (Decimal(16), Decimal(8))


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("week", "days"), [(5, 5), (6, 6)], ids=["five-days", "six-days"]
)
def test_what_is_left_is_paid_by_the_hour(week: int, days: int) -> None:
    """Three months: 40 hours of ferie 337.88, 16 of rests 135.15, 8 are 67.58.

    An hour is 1,464.11 / 173.33 = 8.446951; six days of 160 / 24 hours are
    the same 40 hours as five of 8.
    """
    state = _opening()
    for month in (1, 2):
        state = _run(month, _worker(date(2026, 1, 1), week=week), state).closing_state
    leaver = _worker(date(2026, 1, 1), date(2026, 3, 31), week=week)
    result = _run(3, leaver, state)
    paid = {
        i.item_id.removeprefix("leave_").rsplit("_", 1)[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }

    assert _accrued(result.closing_state)[_FERIE] == Decimal(days)
    assert paid == {
        "ferie": Decimal("337.88"),
        "rol": Decimal("135.15"),
        "ex_festivita": Decimal("67.58"),
    }
