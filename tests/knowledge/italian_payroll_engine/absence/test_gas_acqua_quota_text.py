"""Gas-acqua Arts. 23 and 35: hourly divisor and unresolved daily posting."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "gas-acqua-utilitalia"
_DAY = date(2026, 7, 7)
pytestmark = pytest.mark.census("gas-acqua-utilitalia")


def test_art_35_hourly_absence() -> None:
    """July level 5: (EUR 2,504.52 less EDR EUR 10.33) / 167 = EUR 14.94."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="5",
        month=7,
        events=(AbsenceEvent(_DAY, Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("14.94")


def test_daily_quota_stays_derived() -> None:
    """EUR 2,494.19 / 167 x 38 / 5 = EUR 113.51; a whole day is still gated."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.absence_rules.provenance is not None
    assert work.absence_rules.provenance.status == "derived"
    with pytest.raises(MissingRuleError, match="status derived"):
        regular_period(
            ccnl_id=_AGREEMENT,
            level_code="5",
            month=7,
            events=(AbsenceEvent(_DAY, Decimal("7.6"), working_days=1),),
        )
