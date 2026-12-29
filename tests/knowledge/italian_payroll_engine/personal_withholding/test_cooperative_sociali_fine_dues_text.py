"""Cooperative sociali: the caps of a fine and the delegated union dues.

CCNL 2023-2025, Legacoopsociali edition (sha256
3ed1d09098959f8b7fb50da86d4f6f1bf3a22023bf1d8852614899ed88919440), PDF pages.

- Art. 42 (p. 74): "multa non superiore all'importo di 4 ore della
  retribuzione"; C (p. 76): an absence "non giustificata non superiore a 1
  giorno", "5% della paga globale corrispondente alle ore non lavorate".  C1,
  1,563.80 a month: four hours at 1/165 are 37.91, 5% of a day (1/26) 3.01.
- Art. 22 (pp. 43-44): "una quota mensile", "Le trattenute mensili": on the
  twelve monthly payslips, from the month after the delegation.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodResult
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("cooperative-sociali")


def _run(
    *events: DisciplinaryFineEvent, run: PayrollRun | None = None, dues: bool = False
) -> PeriodResult:
    return commercio_run(
        *events,
        month=6 if run else 3,
        run=run,
        ccnl_id="cooperative-sociali",
        level_code="C1",
        employment_period=EmploymentPeriod(date(2023, 9, 1)),
        union_dues_amount=Decimal(15) if dues else None,
        union_dues_from=date(2026, 3, 1) if dues else None,
    )


@pytest.mark.parametrize(
    ("absence", "days", "cap"),
    [(False, None, "37.91"), (True, 1, "3.01"), (True, 2, "37.91")],
    ids=["other-reason", "one-day", "two-days"],
)
def test_a_fine_stops_at_its_cap(absence: bool, days: int | None, cap: str) -> None:
    """A fine of 50.00 is withheld up to the cap."""
    result = _run(DisciplinaryFineEvent(date(2026, 3, 10), Decimal(50), absence, days))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")

    assert decision.amount == Decimal(cap)


def test_the_dues_of_the_delegation() -> None:
    """15.00 a month off the net, from March; none in the 14th."""
    fourteenth = PayrollRun.fourteenth(2026, 6)

    assert amounts(_run(dues=True), "union_dues") == [Decimal(15)]
    assert _run(dues=True).period_net == _run().period_net - Decimal(15)
    assert amounts(_run(run=fourteenth, dues=True), "union_dues") == []
