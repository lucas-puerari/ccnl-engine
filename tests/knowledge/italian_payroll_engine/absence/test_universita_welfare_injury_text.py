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


def test_workplace_injury_preserves_tabellare_and_ateneo() -> None:
    """2008 arts. 39(1), 35(15) pp. 29-30; 2000 art. 34(8)(a) pp. 51-52.

    The pensionable fixed Ateneo is kept: €1,949.99 + €182.26 = €2,132.25.
    The 18 days after the injury retain their €109.36 Ateneo share.
    €2,132.25 * .80 * .025 = €42.65 in both runs, leaving €2,089.60.
    No separate INAIL advance is payable for this state employee.
    """
    ordinary = _run()
    injured = _run(WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 20)))
    assert ordinary.period_gross == Decimal("2089.60")
    assert injured.period_gross - injured.unpaid_absence_deduction == Decimal("2089.60")
    assert not any(i.kind == "work_injury_item" for i in injured.pay_items)
