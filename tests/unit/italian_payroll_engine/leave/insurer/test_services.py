"""The ferie INAIL paid, withheld as they are taken (Autoscuole art. 23 D c. 5).

Level 4, hired on 1 May 2026: 22 days of ferie a year, 5.5 by the end of July
and 7.33 by August.  80 euro of an INAIL indemnity are kept for the ferie.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.extra_month.insurer.results import WithheldRatei
from italian_payroll_engine.inputs import OpeningBalances
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.insurer.services import (
    WithheldFerie,
    _withholds,
    withheld_ferie,
)
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _taken(days: str) -> LeaveTakenEvent:
    return LeaveTakenEvent(date(2026, 8, 3), LeaveBucket.FERIE, Decimal(days))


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


def test_totals_keep_the_remaining_insurer_part_in_the_leave_account() -> None:
    """The remaining 20 replaces the opening 80 without changing days left."""
    balances = (LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(36), Decimal(12)),)
    totals = _EventTotals(
        *(Decimal(0),) * 7,
        leave=LeaveAccount(balances, insurer_ferie=Decimal(80)),
    )

    updated = WithheldFerie(Decimal(20)).added_to(totals)

    assert updated.leave == LeaveAccount(balances, insurer_ferie=Decimal(20))
