"""The notice of premiums that may miss a pieceworker's minimum profit."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.events import OvertimeEvent, PieceworkEvent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

_DAY = date(2026, 9, 30)


def test_overtime_the_run_prices_in_a_month_of_piecework_raises_the_notice() -> None:
    """Without the roles the run cannot tell a habitual pieceworker."""
    result = run(
        9,
        PieceworkEvent(_DAY, Decimal(100), Decimal(20)),
        OvertimeEvent(_DAY, Decimal(2)),
    )

    (notice,) = (i for i in result.issues if i.capability == "piecework")
    assert notice == CalculationIssue(
        code="pieceworker_role_unstated",
        capability="piecework",
        message=(
            "the month has hours of piecework and overtime, night, holiday or "
            "shift premiums: for a worker who normally works by piecework the "
            "CCNL measures them on the hour raised by the minimum profit, and "
            "the amounts shown do not; state 'cottimista' in Employment.roles "
            "if it is the case, or an empty set if not"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
