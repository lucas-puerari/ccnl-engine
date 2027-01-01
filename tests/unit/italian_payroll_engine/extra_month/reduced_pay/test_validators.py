"""When the history of reduced-pay absences is asked.

School and university: the 13th loses part of the ratei of some absences.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.extra_month.reduced_pay.validators import (
    reduced_pay_issue,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("istruzione-ricerca-aran")
_THIRTEENTH = PayrollRun(run_kind=RunKind.THIRTEENTH, month=12, year=2026)


def _request(**changes: object) -> PeriodCalculationRequest:
    fields: dict[str, object] = {
        "run": _THIRTEENTH,
        "employment_period": EmploymentPeriod(date(2025, 9, 1)),
        "plan_accrual_days": None,
        "thirteenth_reduced_ratei": None,
    }
    return cast("PeriodCalculationRequest", SimpleNamespace(**(fields | changes)))


def test_the_thirteenth_run_asks_for_the_history_it_cannot_see() -> None:
    """A nonblocking notice sourced by the clause."""
    clause = present(_CCNL.parameters.thirteenth_reduced_pay)

    issue = reduced_pay_issue(_request(), _CCNL)

    assert issue is not None
    assert (issue.code, issue.blocks, issue.source) == (
        "thirteenth_reduced_pay_history_unknown",
        False,
        clause.provenance.location,
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"run": None},
        {"run": PayrollRun.regular(2026, 12)},
        {"employment_period": None},
        {"plan_accrual_days": SimpleNamespace()},
        {"thirteenth_reduced_ratei": 0},
        {"employment_period": EmploymentPeriod(date(2026, 12, 1))},
    ],
    ids=["no_run", "regular", "no_period", "year_plan", "stated", "hired_that_month"],
)
def test_nothing_is_asked_when_the_run_has_what_it_needs(
    changes: dict[str, object],
) -> None:
    """Or does not pay the 13th."""
    assert reduced_pay_issue(_request(**changes), _CCNL) is None


def test_a_ccnl_without_an_enabled_clause_asks_nothing() -> None:
    """Commercio has none; a disabled one counts as none."""
    clause = present(_CCNL.parameters.thirteenth_reduced_pay)
    disabled = _CCNL.model_copy(
        update={
            "parameters": _CCNL.parameters.model_copy(
                update={
                    "thirteenth_reduced_pay": clause.model_copy(
                        update={"enabled": False}
                    )
                }
            )
        }
    )
    commercio = load_ccnl("commercio-confcommercio")

    assert reduced_pay_issue(_request(), commercio) is None
    assert reduced_pay_issue(_request(), disabled) is None
