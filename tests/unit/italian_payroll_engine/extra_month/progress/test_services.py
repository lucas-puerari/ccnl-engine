"""The ratei matured that a payslip prints.

Autoscuole hired on 1 May 2026: the 13th of December counts from January, the
14th of June from July of the year before; both have May and June by the end
of June.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.extra_month.progress.services import (
    run_extra_month_progress,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.run.models import PayrollRun, RunKind
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_13TH = ExtraMonthKind.THIRTEENTH
_14TH = ExtraMonthKind.FOURTEENTH


def _context(ended: date | None = None) -> RunContext:
    return settlement_context(
        ccnl_id="autoscuole-unasca",
        month=6,
        period=EmploymentPeriod(date(2026, 5, 1), ended),
    )


@pytest.mark.parametrize(
    ("ended", "months"),
    [
        (None, 2),
        # June has fewer than 15 days of an employment ending on the 10th.
        (date(2026, 6, 10), 1),
    ],
)
def test_each_extra_month_states_its_ratei_and_their_share(
    ended: date | None, months: int
) -> None:
    """One entry for each extra month, in twelfths of it."""
    progress = run_extra_month_progress(_context(ended))

    assert len(progress) == 2
    assert {p.kind: (p.payment_year, p.months, p.fraction) for p in progress} == {
        _13TH: (2026, Decimal(months), Decimal(months) / 12),
        _14TH: (2026, Decimal(months), Decimal(months) / 12),
    }


@pytest.mark.parametrize(
    "run",
    [None, PayrollRun(run_kind=RunKind.THIRTEENTH, month=12, year=2026)],
    ids=["no_run", "extra_month_run"],
)
def test_only_a_regular_or_a_closing_run_states_them(run: PayrollRun | None) -> None:
    """Another run pays or adjusts, it does not accrue."""
    ctx = _context()

    assert (
        run_extra_month_progress(replace(ctx, request=replace(ctx.request, run=run)))
        == ()
    )
