"""The catalog lists for a period exactly the levels a payslip of it accepts."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.errors import InvalidInputError, PayrollEngineError
from italian_payroll_engine.events import PeriodId
from italian_payroll_engine.inputs import Permanent

_ENGINE = PayrollEngine.bundled()
_FEDERDAT_SF = "vigilanza-privata-federdat-sf"


def _level_rejected(level_code: str, period: PeriodId) -> bool:
    """Run a Federdat SF payslip of *period* on *level_code*.

    Returns:
        Whether the run rejects the level as ceased; any other outcome,
        a result or another error, is ``False``.
    """
    run = PeriodInput(
        run=PayrollRun.regular(year=period.year, month=period.month),
        payment_date=date(period.year, period.month, 28),
        employment=Employment(
            ccnl_id=_FEDERDAT_SF, level_code=level_code, contract_type=Permanent()
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
    try:
        _ENGINE.calculate_period(run)
    except InvalidInputError as error:
        return error.field == "Employment.level_code"
    except PayrollEngineError:
        return False
    return False


@pytest.mark.parametrize("period", [PeriodId(2026, 6), PeriodId(2026, 7)])
def test_the_listed_levels_are_the_ones_the_payslip_accepts(period: PeriodId) -> None:
    """June 2026, the month before F ceases, and July, the month it ceases."""
    every = {lv.code for lv in _ENGINE.list_levels(_FEDERDAT_SF)}
    listed = {lv.code for lv in _ENGINE.list_levels(_FEDERDAT_SF, period=period)}

    assert {code for code in every if not _level_rejected(code, period)} == listed


def test_the_month_of_the_end_drops_exactly_the_ceased_level() -> None:
    """F is the one level of Federdat SF the July 2026 payslip rejects."""
    june = {
        lv.code for lv in _ENGINE.list_levels(_FEDERDAT_SF, period=PeriodId(2026, 6))
    }
    july = {
        lv.code for lv in _ENGINE.list_levels(_FEDERDAT_SF, period=PeriodId(2026, 7))
    }

    assert june - july == {"F"}
    assert _level_rejected("F", PeriodId(2026, 7))
    assert not _level_rejected("F", PeriodId(2026, 6))
