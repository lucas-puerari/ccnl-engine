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
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_CHIMICA = load_ccnl("chimica-farmaceutica-federchimica")
_TEXTILE = load_ccnl("tessile-moda-artigianato-confartigianato")
_FERIE = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.FERIE, Decimal(5))
_ROL = LeaveTakenEvent(date(2026, 3, 9), LeaveBucket.ROL, Decimal(8))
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
    *,
    ccnl: CCNL = _CHIMICA,
    kind: RunKind = RunKind.REGULAR,
    events: tuple[object, ...] = (),
    share: str | None = None,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            accrual=accrual,
            settlements=settlements,
            ratei_chain=_CHAIN,
            contract=SimpleNamespace(ccnl=ccnl),
            run_kind=kind,
            request=SimpleNamespace(
                thirteenth_shift_months=months,
                fourteenth_shift_months=months,
                held_roles=frozenset({role}),
                events=events,
                ferie_shift_share=None if share is None else Decimal(share),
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


def _at_night(
    *events: object,
    role: str = "lavoro_notturno",
    accrual: SimpleNamespace | None = None,
    kind: RunKind = RunKind.REGULAR,
    share: str | None = None,
) -> RunContext:
    """Return a run of a night worker of the textile crafts.

    Returns:
        A stand-in for the run.
    """
    return _ctx(
        accrual, role=role, ccnl=_TEXTILE, kind=kind, events=events, share=share
    )


@pytest.mark.parametrize(
    "ctx",
    [
        pytest.param(_at_night(_ROL, _FERIE), id="ferie"),
        pytest.param(_at_night(kind=RunKind.TERMINATION), id="end"),
    ],
)
def test_ferie_with_the_night_by_twelfths_ask_the_part(ctx: RunContext) -> None:
    """Art. 43 (p. 77): a provisional notice that blocks nothing."""
    (issue,) = shift_months_issues(ctx)

    assert issue.code == "ferie_shift_share_unknown"
    assert issue.capability == "base_salary"
    assert issue.fact == "ferie_shift_share"
    assert issue.blocks is False
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.message == (
        "the ferie hold a twelfth of the premium for each month on shifts or on night "
        "work of the year they mature in, and those months are not stated: the run "
        "pays the whole premium; state PeriodFacts.ferie_shift_share"
    )


@pytest.mark.parametrize(
    "ctx",
    [
        pytest.param(_at_night(), id="no-ferie"),
        pytest.param(_at_night(_ROL), id="permit"),
        pytest.param(_at_night(_FERIE, share="0"), id="stated"),
        pytest.param(_at_night(_FERIE, role="capo"), id="other-role"),
        pytest.param(_ctx(events=(_FERIE,)), id="no-twelfths"),
    ],
)
def test_ferie_without_twelfths_ask_nothing(ctx: RunContext) -> None:
    """No ferie in the run, the part stated, or no premium by twelfths."""
    assert shift_months_issues(ctx) == ()


def test_the_extra_month_and_the_ferie_ask_together() -> None:
    """The December run at the end of the employment."""
    ctx = _at_night(accrual=_WHOLE, kind=RunKind.TERMINATION)

    assert [issue.code for issue in shift_months_issues(ctx)] == [
        _CODE,
        "ferie_shift_share_unknown",
    ]
