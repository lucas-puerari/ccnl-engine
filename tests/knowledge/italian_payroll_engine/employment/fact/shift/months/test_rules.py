"""The notices of the months on shifts the extra months need."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")
_CYCLE = {"roles": frozenset({"turno_3x7"})}
_CODE = "thirteenth_shift_months_unknown"


def _codes(result: PeriodResult) -> list[str]:
    return [issue.code for issue in result.issues]


def test_the_runs_carry_the_notice() -> None:
    """December and a dismissal in September; the amount stays computed."""
    assumed = month(12, kind="thirteenth", employment=_CYCLE)
    stated = month(
        12,
        kind="thirteenth",
        employment=_CYCLE,
        facts={"thirteenth_shift_months": 12},
    )
    leaver = month(9, ended=date(2026, 9, 30), employment=_CYCLE)

    assert _codes(assumed).count(_CODE) == 1
    assert _CODE not in _codes(stated)
    assert assumed.period_gross == stated.period_gross
    assert assumed.is_payable is stated.is_payable
    assert _codes(leaver).count(_CODE) == 1
    assert _CODE not in _codes(month(9, employment=_CYCLE))


def test_the_quattordicesima_with_a_monthly_indemnity_asks_its_own() -> None:
    """Lubrificanti e GPL: June, December and the end, each with its fact."""

    def codes(number: int, kind: str = "regular", **facts: int) -> list[str]:
        run = month(
            number, "D", "lubrificanti", kind=kind, employment=_CYCLE, facts=facts
        )
        return [code for code in _codes(run) if "shift_months" in code]

    june = "fourteenth_shift_months_unknown"
    assert codes(6, "fourteenth") == [june]
    assert codes(12, "thirteenth") == [_CODE]
    leaver = month(9, "D", "lubrificanti", ended=date(2026, 9, 30), employment=_CYCLE)
    assert [c for c in _codes(leaver) if "shift_months" in c] == [_CODE, june]
    assert codes(9) == []
    assert codes(6, "fourteenth", fourteenth_shift_months=3) == []
