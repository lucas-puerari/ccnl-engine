"""University welfare and workplace injury in the signed agreements."""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import WelfareEvent, WorkInjuryEvent
from ccnl_engine.inputs import WorkerCategory
from ccnl_engine.period.results import PeriodResult
from tests.knowledge.ccnl_engine.employment.builders import march_run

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


def test_workplace_injury_preserves_full_monthly_pay() -> None:
    """2008 art. 39(1), p. 30 and art. 35(8)(a), p. 28: full pay.

    2026 Collaboratore table B2 p. 22: EUR 23,399.88 / 12 = 1,949.99;
    ateneo EUR 182.26 per month remains on the ordinary payslip.
    The injury from March 2 to 20 cannot reduce the monthly EUR 2,132.25.
    """
    ordinary = _run()
    injured = _run(WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 20)))
    assert ordinary.period_gross == Decimal("2132.25")
    assert injured.period_gross - injured.unpaid_absence_deduction == Decimal("2132.25")
