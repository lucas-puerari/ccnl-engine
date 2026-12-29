"""A termination reads the absences the state already records.

Commercio level 4 from 1 January to 21 May 2026, no absence, every month
closed in order: the May payslip computed alone pays what the plan pays and
does not ask for the absences of the earlier months, which the windows of
the state record.  An import of January to April without the windows still
asks, once.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.inputs import EmploymentPeriod, OpeningBalances
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

_ENGINE = PayrollEngine.bundled()
_EMPLOYMENT = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 5, 21)))
_CODE = "termination_window_absences_unknown"


def _may(state: PeriodState) -> tuple[int, Decimal]:
    """Compute May on ``state``.

    Returns:
        How many blockers name the unknown absences, and the gross.
    """
    result = _ENGINE.calculate_period(
        replace(period(_EMPLOYMENT, 5), opening_state=state)
    )
    return sum(b.detail == _CODE for b in result.blockers), result.period_gross


def test_a_chained_history_needs_no_absence_restated() -> None:
    """January to April closed in order: no window is left unknown.

    May, served 21 days, counts whole for the ferie and the permits (art. 208).
    """
    state = PeriodState.zero()
    for month in range(1, 5):
        state = _ENGINE.calculate_period(
            replace(period(_EMPLOYMENT, month), opening_state=state)
        ).closing_state

    assert _may(state) == (0, Decimal("3606.16"))


def test_an_import_without_windows_asks_once() -> None:
    """The same months imported without their windows: one issue."""
    imported = _ENGINE.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            competence_runs=tuple(
                PayrollRunId(2026, m, RunKind.REGULAR) for m in range(1, 5)
            ),
            inps_bases=(InpsBaseYtd(2026, Decimal(8000), Decimal(0)),),
            recoveries=(),
            surtax_obligations=(),
        )
    )

    blockers, _ = _may(imported)
    assert blockers == 1
