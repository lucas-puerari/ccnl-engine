"""Art. 76 signed coordinated text, PDF p. 190, blind switchboard staff.

"L'indennità giornaliera per i centralinisti non vedenti [...] è fissata in
€ 6, elevata ad € 7 in caso di settimana lavorativa distribuita su cinque
giorni." The employer states the worker's role and qualifying days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("role", "day", "expected"),
    [("blind_switchboard_five", "7", "70.00"), ("blind_switchboard_six", "6", "60.00")],
)
def test_qualifying_days_pay_the_switchboard_rate(
    role: str, day: str, expected: str
) -> None:
    """Ten qualifying days pay ten times the signed daily EUR 7 or EUR 6."""
    result = commercio_run(
        month=3,
        ccnl_id="bancari-abi",
        level_code="3A1",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
        roles=frozenset({role}),
        facts=PeriodFacts(presence_days=10),
    )
    code = "BLIND_FIVE" if day == "7" else "BLIND_SIX"
    assert amounts(result, f"allowance_{code}") == [Decimal(expected)]


def test_no_qualifying_days_pay_no_allowance() -> None:
    """The role alone does not produce a daily allowance."""
    result = commercio_run(
        month=3,
        ccnl_id="bancari-abi",
        level_code="3A1",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
        roles=frozenset({"blind_switchboard_five"}),
        facts=PeriodFacts(presence_days=0),
    )
    assert amounts(result, "allowance_BLIND_FIVE") == []


def test_continuous_switchboard_allowance_is_in_the_declared_tfr_base() -> None:
    """Arts. 76 and 90(2,4), pp. 190, 219: EUR 7 x 10 = EUR 70 in TFR.

    The declared reading excludes only exceptional payments, not daily duty.
    An exhaustive reading of the professional-area list would add zero.
    """
    bases = []
    for days in (0, 10):
        result = commercio_run(
            ccnl_id="bancari-abi",
            level_code="3A1",
            roles=frozenset({"blind_switchboard_five"}),
            facts=PeriodFacts(presence_days=days),
        )
        bases.append(
            Decimal(
                str(
                    next(
                        d.inputs["base"]
                        for d in result.decisions
                        if d.capability == "tfr"
                    )
                )
            )
        )
    assert bases[1] - bases[0] == Decimal(70)
