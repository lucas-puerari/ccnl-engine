"""Signed Assipan 26 February 2025, arts. 45-46 (PDF pp. 57-59)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "panificazione-assipan"
pytestmark = pytest.mark.census("panificazione-assipan")


def _sickness(
    first: date, last: date, *, disabled: bool = False, oncology: bool = False
) -> CalculationDecision:
    """Calculate an industrial bakery sickness episode.

    Returns:
        The sickness decision for the month the episode ends in.
    """
    result = run(
        "regular",
        last.month,
        ccnl=_AGREEMENT,
        employment={
            "level_code": "IIIB",
            "category": WorkerCategory.OPERAIO,
            "roles": frozenset({"certified_disability"} if disabled else ()),
        },
        events=(
            SicknessEpisode(
                "s",
                first,
                last,
                serious_illness_kind=SeriousIllnessKind.ONCOLOGICAL
                if oncology
                else None,
            ),
        ),
    )
    (decision,) = [item for item in result.decisions if item.capability == "sickness"]
    return decision


def test_ordinary_and_protected_sickness_limits() -> None:
    """Day 181 is unpaid but protected for a disabled worker; day 241 is not."""
    first = date(2026, 1, 3)
    ordinary = _sickness(first, date(2026, 7, 2))
    protected = _sickness(first, date(2026, 7, 2), disabled=True)
    assert ordinary.reason_code == "sickness_beyond_comporto"
    assert "indemnified:index=181:units=1:inps=0:worker=0" in str(
        protected.inputs["segments"]
    )
    # Both pay only the employer share of day 180: 2,000.35/26 x (1 - 0.6666).
    assert ordinary.inputs["employer_integration"] == Decimal("25.65")
    assert protected.amount == ordinary.amount
    last_protected = _sickness(first, date(2026, 8, 30), disabled=True)
    assert last_protected.reason_code != "sickness_beyond_comporto"
    assert last_protected.amount == Decimal(0)
    expired = _sickness(first, date(2026, 8, 31), disabled=True)
    assert expired.reason_code == "sickness_beyond_comporto"
    assert expired.amount == Decimal(0)


@pytest.mark.parametrize("disabled", [False, True])
def test_oncology_shares_the_disability_bank(disabled: bool) -> None:
    """Day 240 is protected by either ground, but there is no second bank."""
    first = date(2026, 1, 3)
    last = _sickness(first, date(2026, 8, 30), disabled=disabled, oncology=True)
    expired = _sickness(first, date(2026, 8, 31), disabled=disabled, oncology=True)
    assert last.reason_code != "sickness_beyond_comporto"
    assert expired.reason_code == "sickness_beyond_comporto"
    assert last.amount == expired.amount == Decimal(0)


def test_waiting_rate_for_short_and_long_illnesses() -> None:
    """At a common daily comparator, 3 x 2,000.35/26 is 230.81 in either band."""
    first = date(2026, 3, 2)
    assert _sickness(first, date(2026, 3, 6)).inputs["carenza_pay"] == Decimal("230.81")
    assert _sickness(first, date(2026, 3, 7)).inputs["carenza_pay"] == Decimal("230.81")
