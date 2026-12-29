"""Industria turistica: ferie and paid permits.

CCNL of 14 November 2016 (PDF pages).

- Art. 88, p. 106: "ventisei giorni", in weeks of six; a month worked in part
  gives "un ugual numero di 26mi di un rateo di ferie".
- Art. 71, p. 97: "centoquattro ore, tranne che per gli Stabilimenti balneari,
  parchi e aziende di intrattenimento [...] centotto ore", the thirty-two of the
  abolished holidays included; p. 98: "I permessi non goduti entro l'anno di
  maturazione saranno pagati [...] oppure potranno essere fruiti [...] entro e
  non oltre il 30 giugno dell'anno seguente".
- Raised to 116 hours with the periods of twelve and twenty-four weeks (art. 76,
  p. 100), 128 on a yearly schedule (art. 77, p. 101) and in the hotel chains of
  38 hours, 104 + 24 (art. 173, p. 157), 120 in the collective catering that
  gives them by the week (art. 315, p. 242).
- Art. 71, p. 98: the permits "non maturano per i periodi di assenza del
  lavoratore senza diritto alla retribuzione", but, renewal of 21 December 2024,
  p. 24, "ad esclusione dei periodi di congedo di maternità, congedo di paternità
  obbligatorio e alternativo e congedo parentale".

Hired on 1 January 2026, six months: ferie 13 days, permits 52, 54, 58, 64 and
60 hours.  Hired on 16 June 2026: thirteen days of twenty-six, 26 / 12 x 13 / 26
= 1.0833 days.  Left on 31 October 2026: 104 x 10 / 12 = 86.6667 hours at
1,706.59 / 172, 859.91; 21.6667 days at 1,706.59 / 26, 1,422.16.  Ten hours of
2025 left in June 2026 by who carries them, 99.22.  April 2026:
104 / 12 = 8.6667 hours.  Each day without pay takes a twenty-sixth, the measure
of p. 98 for a month worked in part, "un ugual numero di 26mi di un rateo di
permessi": one day leaves 8.6667 x 25 / 26 = 8.3333, five days 8.6667 x 21 / 26 =
7.0000, the whole month none.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federturismo_cases import CCNL, amount, run
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("industria-turistica-federturismo")


def _month(
    month: int,
    subsector: str = "strutture_alberghiere",
    roles: frozenset[str] = frozenset(),
    hired: date = date(2026, 1, 1),
    ended: date | None = None,
) -> PeriodResult:
    cause = TerminationCause.MUTUAL_AGREEMENT if ended else None
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=CCNL,
                level_code="C2",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, ended, cause),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        )
    )
    return next(
        r
        for r in year.period_results
        if r.run is not None and r.run.run_id == f"2026-{month:02d}-regular"
    )


def _accrued(result: PeriodResult, bucket: LeaveBucket) -> Decimal:
    (balance,) = [b for b in result.leave_balances if b.bucket is bucket]
    return balance.accrued


@pytest.mark.parametrize(
    ("subsector", "role", "hours"),
    [
        ("strutture_alberghiere", None, 52),
        ("imprese_viaggi_turismo", None, 52),
        ("pubblici_esercizi", None, 52),
        ("aria_aperta", None, 52),
        ("stabilimenti_balneari", None, 54),
        ("stabilimenti_balneari_terza_quarta_categoria", None, 54),
        ("parchi", None, 54),
        ("aziende_intrattenimento", None, 54),
        ("strutture_alberghiere", "flessibilita_estesa", 58),
        ("stabilimenti_balneari", "flessibilita_estesa", 58),
        ("strutture_alberghiere", "flessibilita_annua", 64),
        ("strutture_alberghiere", "flessibilita_alberghi_catena", 64),
        ("pubblici_esercizi", "permessi_settimanali_ristorazione_collettiva", 60),
    ],
)
def test_six_months_of_permits_and_of_ferie(
    subsector: str, role: str | None, hours: int
) -> None:
    """Half of the year's hours, and thirteen days of ferie."""
    roles = frozenset() if role is None else frozenset({role})
    june = _month(6, subsector, roles)
    assert _accrued(june, LeaveBucket.ROL) == Decimal(hours)
    assert _accrued(june, LeaveBucket.FERIE) == Decimal(13)


def test_a_month_worked_in_part_gives_its_twenty_sixths() -> None:
    """Thirteen days Monday to Saturday from 16 June."""
    june = _month(6, hired=date(2026, 6, 16))
    assert round(_accrued(june, LeaveBucket.FERIE), 4) == Decimal("1.0833")
    assert round(_accrued(june, LeaveBucket.ROL), 4) == Decimal("4.3333")


def test_the_leave_left_is_paid_at_the_end() -> None:
    """The days over 26, the hours over 172."""
    october = _month(10, ended=date(2026, 10, 31))
    paid = {
        i.item_id.split("_")[1]: i.amount
        for i in october.pay_items
        if i.kind == "leave_settlement_item"
    }
    assert paid == {"ferie": Decimal("1422.16"), "rol": Decimal("859.91")}


def test_the_hours_carried_are_paid_in_june() -> None:
    """Of the employer that lets them be taken after the year."""
    opening = PeriodState.zero()
    left = LeaveBalance(LeaveBucket.ROL, 2025, Decimal(120), Decimal(0))
    state = replace(
        opening, accrual=replace(opening.accrual, leave=LeaveAccount((left,)))
    )
    result = run(6, opening=state, employer={"permit_carryover": True})
    assert amount(result, "leave_rol_2026-06-regular") == Decimal("99.22")


_APRIL = (date(2026, 4, 1), date(2026, 4, 30))


@pytest.mark.parametrize(
    ("event", "hours"),
    [
        (
            AbsenceEvent(
                date(2026, 4, 13),
                Decimal(40),
                end_date=date(2026, 4, 17),
                working_days=5,
                suspends_accrual=False,
            ),
            "7.0000",
        ),
        (
            AbsenceEvent(
                date(2026, 4, 8), Decimal(8), working_days=1, suspends_accrual=False
            ),
            "8.3333",
        ),
        (
            AbsenceEvent(
                _APRIL[0],
                Decimal(172),
                end_date=_APRIL[1],
                working_days=26,
                suspends_accrual=False,
            ),
            "0.0000",
        ),
        (
            ParentalLeaveEvent(*_APRIL, date(2025, 10, 1), ParentalLeaveTaken(0, 0, 0)),
            "8.6667",
        ),
    ],
    ids=["five-days", "one-day", "whole-month", "parental"],
)
def test_no_permit_matures_without_a_right_to_the_pay(
    event: WorkEvent, hours: str
) -> None:
    """The days absent come off, those of the parental leave stay in."""
    april = run(4, events=(event,))
    assert round(_accrued(april, LeaveBucket.ROL), 4) == Decimal(hours)
