"""The last run of a tax year and of an employment."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.context.last_run.rules import (
    installment_run,
    settles_tax_year,
)
from italian_payroll_engine.run.models import RunKind

_ENDS = EmploymentPeriod(date(2025, 1, 1), date(2026, 9, 30))
_REGULAR = RunKind.REGULAR


@pytest.mark.parametrize(
    ("kind", "period", "year", "last", "final"),
    [
        (RunKind.TERMINATION, None, 2026, False, True),
        (_REGULAR, _ENDS, 2026, True, True),
        (_REGULAR, _ENDS, 2026, False, False),
        (_REGULAR, _ENDS, 2025, True, False),
        (_REGULAR, None, 2026, True, False),
        (RunKind.ADJUSTMENT, None, 2026, True, False),
    ],
)
def test_the_run_no_payslip_follows(
    kind: RunKind,
    period: EmploymentPeriod | None,
    year: int,
    last: bool,
    final: bool,
) -> None:
    """A termination, or the last slot of the year the employment ends in."""
    run = installment_run(kind, period, year, takes_last_slot=last)

    assert (run.final, run.adjustment) == (final, kind is RunKind.ADJUSTMENT)


@pytest.mark.parametrize(
    ("kind", "last", "settles"),
    [
        (_REGULAR, True, True),
        (_REGULAR, False, False),
        (RunKind.ADJUSTMENT, True, False),
        (RunKind.TERMINATION, False, True),
    ],
)
def test_the_conguaglio(kind: RunKind, last: bool, settles: bool) -> None:
    """The last slot settles the year; an adjustment takes no slot."""
    run = installment_run(kind, None, 2026, takes_last_slot=last)

    assert settles_tax_year(run, kind, takes_last_slot=last) is settles
