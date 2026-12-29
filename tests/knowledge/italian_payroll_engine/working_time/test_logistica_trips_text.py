"""Logistica: the trips paid at an agreed price, by hand.

Testo unico of 25 September 2025, linee guida per forfettizzazione A, pp. 116-117:
the flat trasferta is paid "anche nel caso in cui il totale dei compensi per
viaggio, diviso per le giornate di attività in trasferta, dia un importo
giornaliero inferiore": it is "il valore giornaliero minimo irriducibile".

Ten days at the flat trasferta of 35.02 are 350.20, all exempt (46.48 a day).
Trips agreed at 600.00 hold 249.80 of overtime, taxable; at 300.00 the flat
trasferta is paid, 350.20, which is 50.20 more than the trips.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import TravelAllowanceEvent, WorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 2)
_STAFF = "logistica-trasporto-confetra"
_DRIVER = "logistica-trasporto-confetra-viaggiante"


def _run(ccnl_id: str, *events: WorkEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="3" if ccnl_id == _STAFF else "C3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    )


def _base(result: PeriodResult) -> Decimal:
    """Return the TFR base of a run.

    Returns:
        Its amount.
    """
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(tfr.inputs["base"]))


def _trips(pay: str | None) -> tuple[str, str]:
    """Pay ten days away.

    Returns:
        The pay of the block and its taxable part.
    """
    event = TravelAllowanceEvent(
        date(2026, 6, 15),
        days=10,
        outside_municipality=True,
        meals_lodging="none",
        daily_amount=Decimal("35.02"),
        trip_pay=None if pay is None else Decimal(pay),
    )
    result = _run(_DRIVER, event)
    (item,) = (i for i in result.pay_items if "evt0" in i.item_id)
    taxed = next(d for d in result.decisions if d.capability == "travel_allowance")
    return str(item.amount), str(taxed.amount)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_overtime_the_trips_hold() -> None:
    """600.00: the flat trasferta and 249.80 of overtime."""
    assert _trips("600.00") == ("600.00", "249.80")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_flat_trasferta_is_the_least() -> None:
    """300.00 pays 350.20, as days without an agreed pay."""
    assert _trips("300.00") == ("350.20", "0.00")
    assert _trips(None) == ("350.20", "0.00")


def test_the_overtime_of_the_trips_is_out_of_the_tfr() -> None:
    """Art. 37 c. 2 does not list the overtime."""
    event = TravelAllowanceEvent(
        date(2026, 6, 15),
        days=10,
        outside_municipality=True,
        meals_lodging="none",
        daily_amount=Decimal("35.02"),
        trip_pay=Decimal(600),
    )
    assert _base(_run(_DRIVER, event)) == _base(_run(_DRIVER))
