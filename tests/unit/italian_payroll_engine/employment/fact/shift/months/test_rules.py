"""The notices of the months on shifts the extra months need."""

from __future__ import annotations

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

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_CHIMICA = load_ccnl("chimica-farmaceutica-federchimica")
_CHAIN = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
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
