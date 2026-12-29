"""Hand oracle: Unionmeccanica-Confapi art. 29 row i, March 2026.

"i) notturno festivo con riposo compensativo 35% 30%" (p. 101): level 4,
(2049.91 + EDR 10.33) / 173 = 11.9089 an hour, 8 hours 95.2712; 35% 33.34
for a worker not on shifts, 30% 28.58 for a turnista.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize(
    ("roles", "band", "amount"),
    [
        (frozenset(), "CONFAPI_NOTTURNO_FESTIVO_RIPOSO", "33.34"),
        (frozenset({"turnista"}), "CONFAPI_NOTTURNO_FESTIVO_RIPOSO_TURNI", "28.58"),
    ],
)
def test_row_i(roles: frozenset[str], band: str, amount: str) -> None:
    """Eight night holiday hours with a compensatory rest."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-confapi",
            level_code="4",
            opening_state=PeriodState.zero(),
            roles=roles,
            events=(
                HolidayWorkEvent(
                    date(2026, 3, 19),
                    hours=Decimal(8),
                    kind=HolidayWorkKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "holiday_work" and d.reason_code == "ccnl_supplement_applied"
    )
    assert (decision.inputs["band_code"], decision.amount) == (band, Decimal(amount))
