"""The ferie INAIL paid, withheld as they are taken (Autoscuole art. 23 D c. 5).

Level 4, hired on 1 May 2026: 22 days of ferie a year, 5.5 by the end of July
and 7.33 by August.  80 euro of an INAIL indemnity are kept for the ferie.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.extra_month.insurer.results import WithheldRatei
from italian_payroll_engine.inputs import OpeningBalances
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.insurer.services import (
    WithheldFerie,
    _withholds,
    withheld_ferie,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.builders_autoscuole import autoscuole_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult

_AUGUST = PayrollRun.regular(2026, 8)


def _july(kept: str | None) -> PeriodState:
    state = PeriodState.zero()
    for month in (5, 6, 7):
        run = PayrollRun.regular(2026, month)
        state = autoscuole_run(run, state).closing_state
    leave = replace(
        state.accrual.leave, insurer_ferie=None if kept is None else Decimal(kept)
    )
    return replace(state, accrual=replace(state.accrual, leave=leave))


def _taken(days: str) -> LeaveTakenEvent:
    return LeaveTakenEvent(date(2026, 8, 3), LeaveBucket.FERIE, Decimal(days))


def _withheld(result: PeriodResult) -> Decimal | None:
    return next(
        (
            i.amount
            for i in result.pay_items
            if i.item_id == "insurer_ferie_2026-08-regular"
        ),
        None,
    )


def _notices(result: PeriodResult) -> list[str]:
    return [i.code for i in result.issues if i.code == "insurer_ferie_unknown"]


@pytest.mark.parametrize(
    ("days", "withheld", "left"),
    [("3", "32.73", "47.27"), ("7", "76.36", "3.64"), ("8", "80", "0")],
    ids=["three", "seven", "more-than-accrued"],
)
def test_the_days_taken_withhold_their_share(
    days: str, withheld: str, left: str
) -> None:
    """80 x 3 / 7.33 = 32.73; all of it past the days accrued."""
    result = autoscuole_run(_AUGUST, _july("80"), _taken(days))
    assert _withheld(result) == Decimal(withheld)
    assert result.closing_state.accrual.leave.insurer_ferie == Decimal(left)
    decision = next(
        d for d in result.decisions if d.reason_code == "insurer_ferie_withheld"
    )
    assert decision.amount == -Decimal(withheld)
    assert decision.rule == (
        "ccnl/autoscuole-unasca:work_rules.insured_absence.injury.extra_months_withheld"
    )
    item = next(i for i in result.pay_items if i.item_id.startswith("insurer_ferie"))
    assert item.source is not None
    assert "ferie" in item.source


def test_without_ferie_the_part_is_kept() -> None:
    """A month without ferie withholds nothing and says nothing."""
    result = autoscuole_run(_AUGUST, _july("80"))
    assert _withheld(result) is None
    assert result.closing_state.accrual.leave.insurer_ferie == 80
    unknown = autoscuole_run(_AUGUST, _july(None))
    assert _notices(unknown) == []
    assert unknown.closing_state.accrual.leave.insurer_ferie is None


def test_the_end_withholds_all_that_is_left() -> None:
    """Ferie taken or not, the whole part leaves the last pay."""
    end = date(2026, 8, 31)
    result = autoscuole_run(_AUGUST, _july("80"), _taken("3"), ended=end)
    assert _withheld(result) == 80
    assert result.closing_state.accrual.leave.insurer_ferie == 0
    assert _notices(autoscuole_run(_AUGUST, _july(None), ended=end)) != []


def test_an_unknown_part_is_a_notice_when_ferie_are_taken() -> None:
    """Nothing withheld, and the field to state."""
    result = autoscuole_run(_AUGUST, _july(None), _taken("3"))
    assert _withheld(result) is None
    notice = next(i for i in result.issues if i.code == "insurer_ferie_unknown")
    assert (notice.status, notice.fact, notice.capability, notice.blocks) == (
        CalculationStatus.PROVISIONAL,
        "insurer_ferie",
        "workplace_injury",
        False,
    )
    assert "OpeningBalances.insurer_ferie" in notice.message
    assert "does not matter without a work injury" in notice.message


def test_the_clause_is_of_the_injury() -> None:
    """Only an injury clause that withholds; no other CCNL."""
    ccnl = load_ccnl("autoscuole-unasca")
    work = ccnl.work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert _withholds(ccnl)
    none = work.insured_absence.model_copy(update={"injury": None})
    for rules in (
        None,
        work.model_copy(update={"insured_absence": None}),
        work.model_copy(update={"insured_absence": none}),
    ):
        assert not _withholds(ccnl.model_copy(update={"work_rules": rules}))
    assert not _withholds(load_ccnl("commercio-confcommercio"))


def test_the_part_of_an_account_is_an_amount() -> None:
    """Zero at the hire, unknown when imported without it, never below zero."""
    assert LeaveAccount().insurer_ferie == 0
    with pytest.raises(InvalidInputError) as raised:
        LeaveAccount(insurer_ferie=Decimal(-1))
    assert raised.value.field == "LeaveAccount.insurer_ferie"


@pytest.mark.parametrize("stated", [None, Decimal(80)], ids=["unknown", "stated"])
@pytest.mark.parametrize("known", [True, False], ids=["balances", "no-balances"])
def test_imported_balances_carry_the_part(stated: Decimal | None, known: bool) -> None:
    """With the leave of the previous provider or without it."""
    balances = OpeningBalances(
        tax_year=2026,
        inps_bases=(),
        recoveries=(),
        surtax_obligations=(),
        leave_balances=() if known else None,
        insurer_ferie=stated,
    )
    state = PayrollEngine.bundled().import_opening_balances(balances)
    assert state.accrual.leave.known is known
    assert state.accrual.leave.insurer_ferie == stated


@pytest.mark.parametrize(
    ("before", "after"),
    [(None, None), (Decimal(0), None), (Decimal(80), Decimal(80))],
    ids=["imported", "zero", "of-another-ccnl"],
)
def test_a_ccnl_without_the_clause_keeps_no_part(
    before: Decimal | None, after: Decimal | None
) -> None:
    """Ferie taken and the employment over: no deduction and no notice."""
    ctx = SimpleNamespace(
        contract=SimpleNamespace(ccnl=load_ccnl("commercio-confcommercio")),
        opening=SimpleNamespace(
            accrual=SimpleNamespace(leave=LeaveAccount(insurer_ferie=before))
        ),
        request=SimpleNamespace(events=(_taken("3"),)),
        closes_employment=True,
    )
    result = withheld_ferie(cast("RunContext", ctx), Decimal(0), LeaveAccount())
    assert result.kept == after
    assert result.withheld == WithheldRatei()


def test_the_end_withholds_the_part_with_no_ferie_taken() -> None:
    """The last pay keeps nothing back for ferie that will not be taken."""
    result = autoscuole_run(_AUGUST, _july("80"), ended=date(2026, 8, 31))
    assert _withheld(result) == 80
    assert result.closing_state.accrual.leave.insurer_ferie == 0


def test_no_ferie_taken_withholds_nothing_with_no_ferie_left() -> None:
    """An account without ferie, before the end: the whole part is kept."""
    ctx = SimpleNamespace(
        contract=SimpleNamespace(ccnl=load_ccnl("autoscuole-unasca")),
        opening=SimpleNamespace(
            accrual=SimpleNamespace(leave=LeaveAccount(insurer_ferie=Decimal(80)))
        ),
        request=SimpleNamespace(events=()),
        closes_employment=False,
    )
    result = withheld_ferie(cast("RunContext", ctx), Decimal(0), LeaveAccount())
    assert result.kept == 80
    assert result.withheld == WithheldRatei()


def test_totals_without_a_leave_account_stay_without_one() -> None:
    """Nothing to update the account of."""
    totals = _EventTotals(*(Decimal(0),) * 7)
    assert WithheldFerie(Decimal(80)).added_to(totals).leave is None
