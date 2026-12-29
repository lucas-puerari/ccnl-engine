"""Commercio, agenti immobiliari FIMAA: protocol 4, art. 3 (2026 text, PDF p. 527).

"Limitatamente alle località riconosciute dalle istituzioni locali di
interesse turistico e in quelle balneari, lacustri e montane a vocazione
turistica e in quelle termali, in caso di prestazione lavorativa durante la
domenica il lavoratore ha diritto, fermo restando il riposo compensativo,
ad una indennità pari al 10 per cento della paga base conglobata di cui
all'art. 216 del CCNL del Terziario, per tutte le ore di lavoro
effettivamente prestate."  March 2026, level 4, eight Sunday hours in a
tourist locality: 1257.46 / 168 x 10% x 8 = 5.99.  Elsewhere the protocol
sets no Sunday rule and the 30% of art. 153 on the hourly normale
retribuzione stands: (1257.46 + 524.22) / 168 x 30% x 8 = 25.45.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import HolidayWorkKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(subsector: str | None, service: str | None) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10), subsector=subsector),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 28),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(
                HolidayWorkEvent(
                    date(2026, 3, 8),
                    hours=Decimal(8),
                    kind=HolidayWorkKind.SUNDAY,
                    service=service,
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _sunday(result: PeriodResult) -> Decimal:
    (item,) = (i for i in result.pay_items if i.item_id.endswith("_evt0"))
    return item.amount


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("service", "amount"),
    [("localita_turistica", "5.99"), (None, "25.45")],
    ids=["tourist-locality", "elsewhere"],
)
def test_the_sunday_of_an_estate_agent(service: str | None, amount: str) -> None:
    """10% of the paga base in a tourist locality, the 30% of art. 153 elsewhere."""
    assert _sunday(_run("agenti_immobiliari", service)) == Decimal(amount)


@pytest.mark.census("commercio-confcommercio")
def test_another_employer_keeps_the_thirty_percent() -> None:
    """An employer of no sub-sector: the 30% of art. 153."""
    assert _sunday(_run(None, None)) == Decimal("25.45")
