"""SMI arts. 33 and 39, signed 2022 PDF pp. 52, 59.

Level 3 March 2026 has an ERN of EUR 1,853.17 / 173 per hour.
Six hours of a rotating six-by-six night shift earn 38% on top of
ordinary monthly pay: 6 x 1,853.17 / 173 x 0.38 = EUR 24.42.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import NightShiftEvent, ShiftKind, ShiftWorkEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_rotating_six_by_six_night_has_its_own_rate() -> None:
    """The rotating night rate is 38%, not 44% of ordinary night work."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(6), kind=ShiftKind.NIGHT),
        ),
    )
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal("24.42")


@pytest.mark.parametrize(
    ("roles", "paid"),
    [(frozenset(), "28.28"), (frozenset({"permanent_night"}), "29.24")],
    ids=["ordinary-44", "permanent-45.5"],
)
def test_ordinary_night_work_outside_the_rotating_shifts(
    roles: frozenset[str], paid: str
) -> None:
    """Art. 39: 44% in general, 45.5% for a worker stably on the night shift.

    Six hours: 6 x 1,853.17 / 173 x 0.44 = 28.28, x 0.455 = 29.24.
    """
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        roles=roles,
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(NightShiftEvent(date(2026, 3, 10), hours=Decimal(6)),),
    )

    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal(paid)
