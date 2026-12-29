"""The bands out of the work-time substitute tax (``SupplementBand.ordinary_tax``).

L. 199/2025 art. 1 c. 10: 15% on the pay of the night, the holidays and the
shifts.  Logistica art. 9 c. 15 pays 50 euro for a week of a changed schedule:
ordinary tax, at the CCNL amount and at one the employer states.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import (
    NightShiftEvent,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands
from italian_payroll_engine.working_time.services import resolve_work_event
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    regular_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 6, 10)
_SERVICE = "settimana_diversa_programmazione"
_STAFF = replace(
    CONCIA_D2,
    ccnl_id="logistica-trasporto-confetra",
    level_code="3",
    category=None,
    roles=frozenset(),
)


def _taxed(event: NightShiftEvent | ShiftWorkEvent) -> tuple[Decimal, Decimal]:
    """Return the substitute tax and the ordinary tax of the run.

    Returns:
        The two amounts.
    """
    request = regular_run(employment=_STAFF, events=(event,))
    result: PeriodResult = PayrollEngine.bundled().calculate_period(request)
    tax = sum(
        (e.amount for e in result.ledger_entries if e.account == "substitute_tax"),
        Decimal(0),
    )
    return tax, result.tax_computation.ordinary_tax


def _week(stated: Decimal | None = None) -> ShiftWorkEvent:
    return ShiftWorkEvent(_DAY, stated, kind=ShiftKind.DAY, shifts=2, service=_SERVICE)


@pytest.mark.parametrize("stated", [None, Decimal(100)], ids=["ccnl", "employer"])
def test_the_allowance_is_ordinary_income(stated: Decimal | None) -> None:
    """100.00 of the band take no 15%; 100.00 of a night take 15.00."""
    tax, ordinary = _taxed(_week(stated))
    night, less = _taxed(NightShiftEvent(_DAY, Decimal(100)))

    assert (tax, night) == (Decimal(0), Decimal("15.00"))
    assert ordinary > less


@pytest.mark.parametrize("stated", [None, Decimal(100)], ids=["ccnl", "employer"])
def test_the_resolution_carries_the_tax_of_the_band(stated: Decimal | None) -> None:
    """The flag of the band, and none for an event without a band."""
    terms = HourlyTerms(
        ccnl=load_ccnl("logistica-trasporto-confetra"),
        level_code="3",
        roles=frozenset(),
    )
    bands = CCNLOvertimeBands()

    assert resolve_work_event(_week(stated), bands, terms).ordinary_tax is True
    unknown = replace(_week(Decimal(100)), service="altro")
    night = NightShiftEvent(_DAY, Decimal(100))
    assert resolve_work_event(unknown, bands, terms).ordinary_tax is False
    assert resolve_work_event(night, bands, terms).ordinary_tax is False
