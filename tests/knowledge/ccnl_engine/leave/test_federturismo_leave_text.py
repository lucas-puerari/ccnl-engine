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

Hired on 1 January 2026, six months: ferie 13 days, permits 52, 54, 58, 64 and
60 hours.  Hired on 16 June 2026: thirteen days of twenty-six, 26 / 12 x 13 / 26
= 1.0833 days.  Left on 31 October 2026: 104 x 10 / 12 = 86.6667 hours at
1,706.59 / 172, 859.91; 21.6667 days at 1,706.59 / 26, 1,422.16.  Ten hours of
2025 left in June 2026 by who carries them, 99.22.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import CompetenceYearPlan, EmployerProfile, Employment, Headcount
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from ccnl_engine.leave.balance.models import LeaveAccount, LeaveBalance
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.federturismo_cases import CCNL, amount, run
from tests.knowledge.ccnl_engine.support import ENGINE

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult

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
