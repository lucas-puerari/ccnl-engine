"""The hire date that the allowances of the staff in service on a day need.

FISM art. 46: the sums of the staff hired by 2018, by 31 August 2023 and by 1
September 2023; the last one is paid from 1 September 2025.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fact.cohort.rules import cohort_allowance_issue
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_LAST = date(2025, 8, 31)
_FIRST = date(2025, 9, 1)


def _context(
    ccnl_id: str, level: str, day: date, hired: date | None = None
) -> RunContext:
    period = None if hired is None else EmploymentPeriod(hired)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(employment_period=period),
            contract=SimpleNamespace(
                level=load_ccnl(ccnl_id).level_by_code(level),
                tctx=SimpleNamespace(competence=day),
            ),
        ),
    )


@pytest.mark.parametrize(
    ("day", "codes"),
    [
        (_LAST, "SALARIO_ANZIANITA_2018, SALARIO_ANZIANITA_2023"),
        (
            _FIRST,
            "SALARIO_ANZIANITA_2018, SALARIO_ANZIANITA_2023, SALARIO_ANZIANITA_2025",
        ),
    ],
)
def test_the_sums_in_force_are_named(day: date, codes: str) -> None:
    """The sum of a role is left to the question on the roles."""
    issue = cohort_allowance_issue(_context("scuole-materne-fism", "VI", day))

    assert issue is not None
    assert issue.message == (
        f"the CCNL pays {codes} to the workers in service on a day and the hire "
        "date is not stated: the amounts shown leave them out; state "
        "Employment.employment_period"
    )
    assert (issue.code, issue.capability, issue.cause, issue.status) == (
        "allowance_hire_date_unknown",
        "base_salary",
        IssueCause.CONDITION,
        CalculationStatus.INCOMPLETE,
    )
    assert issue.blocks


@pytest.mark.parametrize(
    "context",
    [
        _context("scuole-materne-fism", "VI", _FIRST, date(2026, 1, 1)),
        _context("commercio-confcommercio", "4", _FIRST),
    ],
    ids=["hire-stated", "no-such-sum"],
)
def test_nothing_to_ask(context: RunContext) -> None:
    """The hire date is known, or decides nothing."""
    assert cohort_allowance_issue(context) is None
