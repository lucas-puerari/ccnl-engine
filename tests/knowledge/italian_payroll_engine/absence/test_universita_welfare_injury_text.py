"""University welfare and workplace injury in the signed agreements."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import WelfareEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("universita-aran")


def _run(*events: WelfareEvent | WorkInjuryEvent) -> PeriodResult:
    return march_run(
        "universita-aran", "COLLABORATORE", WorkerCategory.IMPIEGATO, *events
    )


def test_locally_funded_welfare_benefit() -> None:
    """2024 art. 110(1-2), p. 133: the university sets the benefit locally.

    If it awards two family subsidies of EUR 20 each, the employer bears
    EUR 40; no national monthly welfare rate is prescribed.
    """
    ordinary = _run()
    awarded = _run(WelfareEvent(date(2026, 3, 10), Decimal("40.00")))
    assert awarded.period_gross == ordinary.period_gross
    assert awarded.period_employer_cost - ordinary.period_employer_cost == Decimal(
        "40.00"
    )


def test_workplace_injury_preserves_fundamental_not_accessory_pay() -> None:
    """2008 art. 39(1) PDF p. 30 cites art. 35(8)(a) PDF p. 28.

    Collaboratore tabellare is EUR 23,399.88 / 12 = 1,949.99 (B2 PDF
    p. 22); Ateneo is accessory under art. 83 PDF p. 60: EUR 182.26.
    The injury day itself retains normal pay; March 3-20 loses Ateneo:
    Full virtual pay of 2,132.25 x .80 x .025 gives 42.65 in both runs.
    Paid gross with injury is 2,022.89 - 42.65 = 1,980.24.
    18 x EUR 182.26 / 30 = EUR 109.36. No separate INAIL advance is
    payable for this state employee.
    """
    ordinary = _run()
    injured = _run(WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 20)))
    assert ordinary.period_gross == Decimal("2089.60")
    assert injured.period_gross - injured.unpaid_absence_deduction == Decimal("1980.24")
