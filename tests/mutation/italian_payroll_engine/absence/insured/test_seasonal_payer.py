"""Who pays the INPS indemnity of the insured leaves of a seasonal worker.

Turismo, level 4 impiegato in March 2026, 1,660.69: the indemnity of a day is
1,660.69 x 14 / 12 / 30 = 64.5824.  Two days of paternity or gender-violence
leave are 129.16, two of parental leave at 80% 103.33, two half days 51.67, a
whole month of maternity 31 x 80% = 1,601.64.  INPS pays them to a seasonal
worker (D.L. 663/1979 art. 1 c. 6): they leave the payslip.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from italian_payroll_engine.inputs import FixedTerm, NaspiExclusion, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("turismo-federalberghi")

_BASE = InpsSicknessBase(Decimal("1660.69"), Decimal(0))
_DAYS = (date(2026, 3, 9), date(2026, 3, 10))
_BORN = date(2025, 12, 1)
_NONE_TAKEN = ParentalLeaveTaken(0, 0, 0)
_LEAVES = pytest.mark.parametrize(
    ("event", "capability", "indemnity"),
    [
        (
            MaternityLeaveEvent(
                date(2026, 3, 1), date(2026, 7, 31), maternity_base_pay=_BASE
            ),
            "maternity_leave",
            "1601.64",
        ),
        (
            PaternityLeaveEvent(_DAYS, paternity_base_pay=_BASE),
            "paternity_leave",
            "129.16",
        ),
        (
            ParentalLeaveEvent(*_DAYS, _BORN, _NONE_TAKEN, parental_base_pay=_BASE),
            "parental_leave",
            "103.33",
        ),
        (
            HourlyParentalLeaveEvent(
                tuple(LeaveHours(day, Decimal(4)) for day in _DAYS),
                _BORN,
                _NONE_TAKEN,
                Decimal(8),
                parental_base_pay=_BASE,
            ),
            "parental_leave",
            "51.67",
        ),
        (
            GenderViolenceLeaveEvent(
                days=_DAYS, days_taken_before=Decimal(0), violence_base_pay=_BASE
            ),
            "gender_violence_leave",
            "129.16",
        ),
    ],
    ids=["maternity", "paternity", "parental", "hourly", "violence"],
)


def _run(event: WorkEvent, exclusion: NaspiExclusion | None) -> PeriodResult:
    contract = FixedTerm(renewals=0, naspi_exclusion=exclusion)
    worker = {"category": WorkerCategory.IMPIEGATO, "contract_type": contract}
    return run("regular", 3, events=(event,), employment=worker)


@_LEAVES
def test_inps_pays_the_seasonal_worker(
    event: WorkEvent, capability: str, indemnity: str
) -> None:
    """The gross loses the whole indemnity against a run that advances it."""
    direct = _run(event, NaspiExclusion.SEASONAL)
    advanced = _run(event, None)

    (paid,) = (d for d in direct.decisions if d.capability == capability)
    (held,) = (d for d in advanced.decisions if d.capability == capability)
    assert paid.inputs["indemnity"] == held.inputs["indemnity"] == Decimal(indemnity)
    assert paid.inputs["indemnity_advanced"] == "no"
    assert held.inputs["indemnity_advanced"] == "yes"
    shares = [
        sum(
            (i.amount for i in r.pay_items if i.item_id.endswith("_evt0_inps")),
            Decimal(0),
        )
        for r in (direct, advanced)
    ]
    assert shares == [Decimal(0), Decimal(indemnity)]


@_LEAVES
def test_a_contract_not_stated_as_seasonal_or_not_gives_a_notice(
    event: WorkEvent, capability: str, indemnity: str
) -> None:
    """The indemnity is advanced whole, and the notice does not block."""
    stated = _run(event, NaspiExclusion.SEASONAL)
    result = _run(event, None)

    (issue,) = (i for i in result.issues if i.code == "inps_seasonal_payer_unknown")
    assert (issue.capability, issue.blocks) == (capability, False)
    (paid,) = (i for i in result.pay_items if i.item_id.endswith("_evt0_inps"))
    assert paid.amount == Decimal(indemnity)
    assert "inps_seasonal_payer_unknown" not in {i.code for i in stated.issues}
