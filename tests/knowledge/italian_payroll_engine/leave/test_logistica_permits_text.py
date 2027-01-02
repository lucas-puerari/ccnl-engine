"""Logistica arts. 9 c. 14, 14, 22 and 56: ROL, ex festività, study, part time.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 9 c. 14 (p. 28): "40 ore annuali complessive in 5 gruppi di 8 ore
  ciascuno da usufruire mediante permessi individuali e/o collettivi
  retribuiti in ragione di anno di servizio o frazione di esso";
- art. 14 c. 1 (p. 40): "Gruppi di quattro o otto ore di permesso individuale
  retribuito in sostituzione delle 4 festività abolite", 32 hours a year;
- art. 22 c. 3 (p. 44): "30 ore annue di permessi retribuiti" to the student
  workers; c. 6: "200 ore triennali ciascuno, che potranno anche essere
  utilizzate in un solo anno";
- art. 56 c. 20 (p. 71): the clauses apply in proportion to a part-time
  worker; c. 22: on a change between full and part time "i ratei di
  retribuzione globale mensili relativi a tutti gli istituti [...] sono
  calcolati in misura proporzionale all'effettiva durata della prestazione
  lavorativa nei due distinti periodi".

A full-time year matures 40 and 32 hours.  Six months full time and six at
20 of 40 hours: 20 + 10 = 30 of ROL and 16 + 8 = 24 of ex festività.

Art. 9 c. 14 and art. 14 c. 3: the hours not taken by 31 December lapse and
are paid "con la retribuzione in atto al momento della scadenza entro il mese
di aprile successivo".  At level 3 an hour is 1,946.84 / 168 (1,916.84 and
30.00; the EDR of 2021 is out) = 11.588333: 24 hours of ROL are 278.12, 32 of
ex festività 370.83.

Art. 60 c. 7 (p. 85): the employer may replace the patron saint holiday of the
travelling staff with 10 hours of permits, maturing on the day and paid as art.
9 c. 14 says.  Level C3, gone on 30 September 2026: 10 x 2,021.61 / 168 =
120.33.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.events import WorkEvent

_LOGISTICA = "logistica-trasporto-confetra"

_HIRED = date(2026, 1, 1)
_FULL = Employment(
    ccnl_id=_LOGISTICA,
    level_code="3",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(_HIRED, None),
    seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
    roles=frozenset(),
    pension_fund=NoPensionFund(),
    tfr_fund=no_tfr_fund(2026),
    tfr_treasury_fund=False,
)
_HALF = replace(
    _FULL,
    weekly_hours=WeeklyHours(Decimal(20)),
    full_time_weekly_hours=WeeklyHours(Decimal(40)),
)


def _run(
    month: int,
    employment: Employment,
    opening: PeriodState,
    *events: WorkEvent,
) -> PeriodResult:
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=employment,
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
            opening_state=opening,
        )
    )


@cache
def _state(months: int, half_from: int = 13) -> PeriodState:
    """Return the state after the first ``months`` of 2026.

    Returns:
        The closing state, the worker at half time from ``half_from``.
    """
    if months == 0:
        return fresh_tax_year(2026)
    worker = _FULL if months < half_from else _HALF
    return _run(months, worker, _state(months - 1, half_from)).closing_state


def _hours(state: PeriodState, bucket: LeaveBucket) -> tuple[Decimal, Decimal]:
    (balance,) = (b for b in state.accrual.leave.balances if b.bucket is bucket)
    return balance.accrued, balance.taken


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("bucket", "yearly"),
    [(LeaveBucket.ROL, 40), (LeaveBucket.EX_FESTIVITA, 32)],
    ids=["rol", "ex-festivita"],
)
def test_a_year_matures_the_hours_of_the_clause(
    bucket: LeaveBucket, yearly: int
) -> None:
    """40 hours of ROL and 32 of ex festività over twelve months."""
    assert _hours(_state(12), bucket) == (Decimal(yearly), Decimal(0))


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    "bucket", [LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA], ids=["rol", "ex-festivita"]
)
def test_a_group_of_eight_hours_leaves_the_pay_whole(bucket: LeaveBucket) -> None:
    """Eight hours taken in June: out of the balance, the pay of the month whole."""
    taken = LeaveTakenEvent(date(2026, 6, 10), bucket, Decimal(8))
    plain = _run(6, _FULL, _state(5))
    leave = _run(6, _FULL, _state(5), taken)

    assert leave.period_gross == plain.period_gross == Decimal("1956.54")
    assert _hours(leave.closing_state, bucket)[1] == Decimal(8)


@pytest.mark.parametrize(
    ("bucket", "hours"),
    [(LeaveBucket.ROL, 30), (LeaveBucket.EX_FESTIVITA, 24)],
    ids=["rol", "ex-festivita"],
)
def test_the_permits_mature_at_the_hours_of_each_period(
    bucket: LeaveBucket, hours: int
) -> None:
    """Art. 56 c. 22: half time from July, three quarters of the year."""
    assert _hours(_state(12, 7), bucket) == (Decimal(hours), Decimal(0))


@pytest.mark.census("logistica-trasporto-confetra")
def test_april_pays_the_hours_left_of_the_year_before() -> None:
    """24 hours of ROL and 32 of ex festività of 2025: 278.12 and 370.83."""
    zero = fresh_tax_year(2026)
    left = LeaveAccount((
        LeaveBalance(LeaveBucket.ROL, 2025, Decimal(480), Decimal(192)),
        LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal(384), Decimal(0)),
    ))
    opening = replace(zero, accrual=replace(zero.accrual, leave=left))
    hired = date(2025, 1, 1)
    worker = replace(
        _FULL,
        employment_period=EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    paid = {
        i.item_id.removeprefix("leave_").rsplit("_", 1)[0]: i.amount
        for i in _run(4, worker, opening).pay_items
        if i.item_id.startswith("leave_")
    }

    assert paid == {"rol": Decimal("278.12"), "ex_festivita": Decimal("370.83")}


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("kind", "hours"),
    [(StudyPermitKind.EXAM_PREPARATION, 30), (StudyPermitKind.RIGHT_TO_STUDY, 200)],
    ids=["thirty-a-year", "two-hundred-in-three-years"],
)
def test_the_study_permits_leave_the_pay_whole(
    kind: StudyPermitKind, hours: int
) -> None:
    """Every hour granted keeps the pay; one more is refused; half at half time."""
    day = date(2026, 6, 10)
    whole = StudyPermitEvent(day, kind, Decimal(8), Decimal(hours - 8))
    past = StudyPermitEvent(day, kind, Decimal(1), Decimal(hours))
    half = StudyPermitEvent(day, kind, Decimal(1), Decimal(hours) / 2)
    plain = _run(6, _FULL, _state(5))

    assert _run(6, _FULL, _state(5), whole).period_net == plain.period_net
    with pytest.raises(InvalidInputError):
        _run(6, _FULL, _state(5), past)
    with pytest.raises(InvalidInputError):
        _run(6, _HALF, _state(5), half)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("choice", "paid"),
    [("permits", [Decimal("120.33")]), ("holiday", [])],
    ids=["replaced", "kept"],
)
def test_the_ten_hours_in_place_of_the_patron(
    choice: str, paid: list[Decimal]
) -> None:
    """The run of the end pays the hours matured on 19 September."""
    hired = date(2025, 1, 2)
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 9),
            payment_date=date(2026, 9, 27),
            employment=replace(
                _FULL,
                ccnl_id="logistica-trasporto-confetra-viaggiante",
                level_code="C3",
                category=WorkerCategory.OPERAIO,
                employment_period=EmploymentPeriod(hired, date(2026, 9, 30)),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                legacy_section_applicable=False,
                patron_saint_day="09-19",
                options={"patron_permits": choice},
            ),
        )
    )

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("leave_patrono_")
    ] == paid
