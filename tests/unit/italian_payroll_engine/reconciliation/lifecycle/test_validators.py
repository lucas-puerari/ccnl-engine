"""A regular run outside the months of the employment is reported."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.schedule.models import (
    AccrualWindow,
    ExtraMonthKind,
)
from italian_payroll_engine.reconciliation.lifecycle.validators import (
    check_extra_month_accrual_limit,
    check_run_within_employment,
)
from italian_payroll_engine.reconciliation.transition.validators import run_id_of
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
    RunFacts,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import ResultBuilder


def test_the_violation_names_the_run_and_the_employment() -> None:
    """A run before a hire of 2030."""
    result = ResultBuilder().build()
    facts = RunFacts(employment_period=EmploymentPeriod(date(2030, 1, 1)))

    assert check_run_within_employment(result, facts) == [
        ReconciliationViolation(
            InvariantCode.RUN_WITHIN_EMPLOYMENT,
            f"regular run '{run_id_of(result)}' is outside the employment "
            "2030-01-01 to None",
        )
    ]


@pytest.mark.parametrize("later", [5, 6, 7])
def test_extra_month_limit_is_totalled_per_window(later: int) -> None:
    """Six earlier ratei plus the later ratei may reach twelve but not thirteen."""
    start = date(2026, 1, 1)
    window = AccrualWindow(start, start, date(2026, 12, 31))
    facts = RunFacts(
        accruals=(
            ExtraMonthAccrual(ExtraMonthKind.THIRTEENTH, window, 6),
            ExtraMonthAccrual(ExtraMonthKind.THIRTEENTH, window, later),
            ExtraMonthAccrual(ExtraMonthKind.FOURTEENTH, window, 4),
        )
    )
    findings = check_extra_month_accrual_limit(facts)
    if later == 7:
        assert findings == [
            ReconciliationViolation(
                InvariantCode.EXTRA_MONTH_ACCRUAL_LIMIT,
                "thirteenth of the window from 2026-01-01 "
                "pays 13 months of ratei, above 12",
                Decimal(12),
                Decimal(13),
            )
        ]
    else:
        assert not findings
