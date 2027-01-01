"""The absences without pay of a month, less those the CCNL pays in part."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.accrual.absence.services import month_absences
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("reason", "share"),
    [(None, Decimal(1) / 21), ("child_sickness", Decimal(0))],
    ids=["without-pay", "paid-in-part"],
)
def test_a_day_the_ccnl_pays_in_part_is_not_counted(
    reason: str | None, share: Decimal
) -> None:
    """One day of April 2026, which has 21 working days of a week of five."""
    ccnl = load_ccnl("metalmeccanico-confapi")
    event = AbsenceEvent(date(2026, 4, 7), Decimal(8), reason=reason)
    request = PeriodCalculationRequest(
        PeriodId(2026, 4),
        date(2026, 4, 30),
        ccnl.meta.ccnl_id,
        ccnl.levels[0].code,
        EMPLOYER,
        events=(event,),
    )
    ctx = SimpleNamespace(
        request=request,
        repo=bundled_repository(),
        contract=SimpleNamespace(
            ccnl=ccnl,
            level=ccnl.levels[0],
            tctx=SimpleNamespace(competence=date(2026, 4, 1)),
        ),
    )

    assert month_absences(cast("RunContext", ctx), frozenset()).share == share
