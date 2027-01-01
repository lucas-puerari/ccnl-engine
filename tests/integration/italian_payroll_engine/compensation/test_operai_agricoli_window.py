"""Operai agricoli e florovivaisti: tables, apprentices and shift holidays.

- Accordo of 27 October 2023 (UILA, signed, sha256
  64e7b93cae86cb9a6cdf9c2af05eb36ed4760a77a0a9d64f0c4bc68c918fb6b1),
  Allegato n. 1, PDF p. 6: from 1 January 2025 Area 1 1.458,61, Area 2
  1.330,25, Area 3 991,85 a month; florovivaisti 8,83 / 8,09 / 7,60 an hour.
- Art. 54-bis of the verbale of 28 May 2026 starts on 1 January 2027: the
  tables cover the whole window from 1 January 2024, when the minimi of the
  CCNL of 2022 take effect in every province (accord of 2023, p. 4).
- Allegato 10: the apprentice keeps the destination area, Area1 in March
  2026 is paid 1458.61, not the Area3 991.85.
- Art. 43 (PDF p. 48): the agricoli's holiday hours in regular shifts are
  paid "soltanto" 10%.  Area3, 8 hours on 25 April 2026: 991.85 / 169 x 8
  x 10% = 4.695, 4.70; outside shifts 35%: 16.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")


def _run(
    level: str,
    contract: Permanent | Apprentice,
    month: int = 3,
    events: tuple[HolidayWorkEvent, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="operai-agricoli-florovivaisti",
                level_code=level,
                seniority=new_hire(2025),
                roles=frozenset(),
                contract_type=contract,
                employment_period=EmploymentPeriod(date(2025, 3, 1)),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector="agricoli"),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005", events=events),
        )
    )


def _base(result: PeriodResult) -> Decimal:
    (amount,) = (
        d.amount for d in result.decisions if d.reason_code == "pay_chain_applied"
    )
    assert amount is not None
    return amount


@pytest.mark.parametrize(
    ("level", "months", "paid"),
    [
        ("Area1", 6, "1458.61"),
        ("Area1", 18, "1458.61"),
        ("Area2", 6, "1330.25"),
        ("Area3", 6, "991.85"),
    ],
)
def test_the_apprentice_keeps_the_area(level: str, months: int, paid: str) -> None:
    """The minimo of the destination area in every period."""
    assert _base(_run(level, Apprentice(months_elapsed=months))) == Decimal(paid)


@pytest.mark.parametrize(
    ("service", "paid"), [("periodic_shift", "4.70"), (None, "16.43")]
)
def test_holiday_hours_in_regular_shifts(service: str | None, paid: str) -> None:
    """10% in regular periodic shifts, 35% otherwise."""
    event = HolidayWorkEvent(date(2026, 4, 25), hours=Decimal(8), service=service)
    result = _run("Area3", Permanent(), month=4, events=(event,))
    (amount,) = (
        d.amount for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    )

    assert amount == Decimal(paid)
