"""2015 ABI annexes 6 and 7, retained by current art. 100 transition c. 5."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    DismissalGround,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("population", "ordinary", "preserved"),
    [
        (200000, "62.75", "79.40"),
        (200001, "69.02", "87.34"),
        (500001, "75.30", "95.29"),
        (1000001, "81.57", "103.22"),
    ],
)
def test_former_second_area_uses_the_preserved_mission_band(
    population: int, ordinary: str, preserved: str
) -> None:
    """Six full days pay six times the old annex 7 rate, not the unified one."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 9),
        days=6,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(24),
        destination_population=population,
    )
    for roles, expected in [
        (frozenset(), ordinary),
        (frozenset({"integration_2019"}), preserved),
    ]:
        result = commercio_run(
            trip, ccnl_id="bancari-abi", level_code="1e2A", roles=roles
        )
        assert [
            i.amount for i in result.pay_items if i.kind == "travel_allowance_item"
        ] == [Decimal(expected) * 6]


def test_former_second_area_uses_the_preserved_notice() -> None:
    """Annex 6: 45 days or two months; March base is 2479.45 + 2 x 34.66."""
    worker = Leaver(
        "bancari-abi",
        "1e2A",
        date(2019, 3, 31),
        WorkerCategory.IMPIEGATO,
        roles=frozenset({"maximum_improved_company_pension"}),
    )
    for roles, months in [
        (worker.roles, Decimal("1.5")),
        (worker.roles | {"integration_2019"}, Decimal(2)),
    ]:
        result = terminate(
            worker._replace(roles=roles),
            date(2026, 3, 31),
            TerminationCause.DISMISSAL,
            ground=DismissalGround.INCAPACITY,
        )
        assert [
            i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
        ] == [(Decimal("2548.77") * 13 / 12 * months).quantize(Decimal("0.01"))]
