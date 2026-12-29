"""2023 renewal Art. 9 c. 4, PDF p. 14: credited absences.

Ordinary ROL is 52 hours a year, 52/12 = 4.333333... hours for
January. Five days of compulsory paternity plus three monthly L. 104
days count as work for this purpose; they do not cost the worker any
of the 4.333333... hours (about EUR 14.71 at level I if wrongly lost).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisabilityPermitEvent, PaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_paternity_and_law_104_days_keep_rol_entitlement() -> None:
    """The signed 2023 change is effective since February 2023."""
    days = tuple(date(2026, 1, n) for n in (5, 6, 7, 8, 9))
    permits = tuple(date(2026, 1, n) for n in (12, 13, 14))

    def earned(
        events: tuple[PaternityLeaveEvent | DisabilityPermitEvent, ...],
    ) -> Decimal:
        result = run(
            "regular",
            1,
            ccnl="gomma-plastica-federazione-gomma-plastica",
            events=events,
            employment={"level_code": "I", "category": WorkerCategory.OPERAIO},
        )
        (rol,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.ROL]
        return rol.accrued

    full = earned(())
    assert full == Decimal(52) / 12
    assert earned((PaternityLeaveEvent(days), DisabilityPermitEvent(permits))) == full
