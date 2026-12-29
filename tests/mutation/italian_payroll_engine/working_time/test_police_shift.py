"""Polizia di Stato: the territory-control allowance per shift.

D.P.R. 57/2022 art. 16 c. 1: "un'indennità, per turno di servizio, di euro
5,00 per le fasce serali e di euro 10,00 per le fasce notturne, in
relazione all'effettivo impiego nei servizi esterni di pronto intervento e
soccorso pubblico".  Four night shifts: 4 x 10.00 = 40.00; three evening
shifts: 3 x 5.00 = 15.00.  Another service: no shift allowance.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import ShiftKind, ShiftWorkEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _shift_amount(roles: frozenset[str], kind: ShiftKind, shifts: int) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="forze-polizia-ordinamento-civile",
            level_code="AGENTE",
            opening_state=PeriodState.zero(),
            roles=roles,
            events=(ShiftWorkEvent(date(2026, 3, 10), kind=kind, shifts=shifts),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "shift_work" and d.reason_code == "ccnl_supplement_applied"
    )
    assert decision.amount is not None
    return decision.amount


@pytest.mark.census("forze-polizia-ordinamento-civile")
@pytest.mark.parametrize(
    ("roles", "kind", "shifts", "amount"),
    [
        (frozenset({"territory_control"}), ShiftKind.NIGHT, 4, "40.00"),
        (frozenset({"territory_control"}), ShiftKind.DAY, 3, "15.00"),
        (frozenset(), ShiftKind.NIGHT, 4, "0.00"),
    ],
)
def test_the_allowance_of_the_territory_control_shifts(
    roles: frozenset[str], kind: ShiftKind, shifts: int, amount: str
) -> None:
    """The amount per shift of the role, nothing outside those services."""
    assert _shift_amount(roles, kind, shifts) == Decimal(amount)
