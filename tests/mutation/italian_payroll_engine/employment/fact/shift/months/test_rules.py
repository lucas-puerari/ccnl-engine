"""The notices of the months on shifts the extra months need."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.shift.months.rules import (
    shift_months_issues,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_CHIMICA = load_ccnl("chimica-farmaceutica-federchimica")
_CHAIN = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
_CYCLE = {"roles": frozenset({"turno_3x7"})}
_CODE = "thirteenth_shift_months_unknown"


def _matured(kind: ExtraMonthKind, fraction: str = "1") -> SimpleNamespace:
    return SimpleNamespace(kind=kind, fraction=Decimal(fraction))


_WHOLE = _matured(ExtraMonthKind.THIRTEENTH)


def _ctx(
    accrual: SimpleNamespace | None = None,
    settlements: tuple[SimpleNamespace, ...] = (),
    role: str = "turno_3x7",
    sector: str | None = None,
    months: int | None = None,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            accrual=accrual,
            settlements=settlements,
            ratei_chain=_CHAIN,
            contract=SimpleNamespace(ccnl=_CHIMICA),
            request=SimpleNamespace(
                thirteenth_shift_months=months,
                fourteenth_shift_months=months,
                held_roles=frozenset({role}),
                employer=SimpleNamespace(subsector=sector),
            ),
        ),
    )


@pytest.mark.parametrize(
    "ctx",
    [
        pytest.param(_ctx(_WHOLE), id="tredicesima"),
        pytest.param(
            _ctx(None, (_matured(ExtraMonthKind.FOURTEENTH), _WHOLE)), id="end"
        ),
        pytest.param(_ctx(_WHOLE, sector="abrasivi"), id="abrasivi-3x7"),
        pytest.param(
            _ctx(_matured(ExtraMonthKind.THIRTEENTH, "0.5")), id="half-a-year"
        ),
    ],
)
def test_a_tredicesima_with_the_average_asks_the_months(ctx: RunContext) -> None:
    """A provisional notice that names the fact and blocks nothing."""
    (issue,) = shift_months_issues(ctx)

    assert issue.code == _CODE
    assert issue.capability == "base_salary"
    assert issue.fact == "thirteenth_shift_months"
    assert issue.blocks is False
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.message == (
        "the tredicesima holds a twelfth of the pay of the shifts for each month on "
        "shifts, and those months are not stated: the run takes every matured month as "
        "on shifts; state PeriodFacts.thirteenth_shift_months"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        pytest.param(_ctx(), id="regular"),
        pytest.param(_ctx(_matured(ExtraMonthKind.FOURTEENTH)), id="quattordicesima"),
        pytest.param(
            _ctx(_matured(ExtraMonthKind.THIRTEENTH, "0")), id="nothing-matured"
        ),
        pytest.param(_ctx(_WHOLE, role="caposquadra"), id="no-shift-role"),
        pytest.param(_ctx(_WHOLE, sector="lubrificanti"), id="other-chapter"),
        pytest.param(_ctx(_WHOLE, role="due_turni", sector="abrasivi"), id="no-rate"),
        pytest.param(_ctx(_WHOLE, months=6), id="stated"),
        pytest.param(_ctx(_WHOLE, months=0), id="stated-zero"),
    ],
)
def test_nothing_is_asked_without_an_average(ctx: RunContext) -> None:
    """No tredicesima, no average in it, or the months stated."""
    assert shift_months_issues(ctx) == ()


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
