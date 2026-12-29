"""The notice of an una tantum paid whole to a hire of its vacancy.

Autoscuole, renewal of 18 November 2026, art. 50: 500 euro at level 4 in
January 2027, for the vacancy from 1 January 2024.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.validators import (
    una_tantum_hire_issue,
    una_tantum_issues,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    PriorYearTaxFacts,
    TerminationCause,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_FIAIP = "agenti-immobiliari-fiaip"


def _context(
    period: EmploymentPeriod | None,
    ccnl_id: str = "autoscuole-unasca",
    level: str = "4",
    paid: date = date(2027, 1, 27),
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=load_ccnl(ccnl_id)),
            run_kind=RunKind.REGULAR,
            request=SimpleNamespace(
                period_id=PeriodId(paid.year, paid.month),
                employer=SimpleNamespace(subsector=None),
                una_tantum_advance=None,
                payment_date=paid,
                level_code=level,
                employment_period=period,
                weekly_hours=None,
                full_time_weekly_hours=None,
                contract_type=Permanent(),
                category=None,
                prior_year=PriorYearTaxFacts(),
                una_tantum_reduced_months=None,
            ),
        ),
    )


def test_the_notice() -> None:
    """It names the clause, both readings and blocks nothing."""
    issue = una_tantum_hire_issue(_context(EmploymentPeriod(date(2024, 1, 1))))

    assert issue is not None
    assert (issue.code, issue.capability) == (
        "una_tantum_hire_share_unstated",
        "una_tantum",
    )
    assert (issue.status, issue.cause, issue.blocks) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.RULE,
        False,
    )
    assert issue.message == (
        "the una tantum UT_2027 is paid whole: the CCNL does not state who is "
        "owed it in full. The other reading pays a worker hired from 2024-01-01 "
        "on in proportion to the months of service up to 2026-10-31, and nothing "
        "to a later hire; check it"
    )
    assert issue.source is not None
    assert issue.source.section == "Art. 50 una tantum"


@pytest.mark.parametrize(
    "period",
    [
        None,
        EmploymentPeriod(date(2023, 12, 31)),
        EmploymentPeriod(date(2024, 5, 1), date(2026, 12, 31)),
        EmploymentPeriod(date(2027, 2, 1)),
    ],
    ids=["not-stated", "before", "gone", "later"],
)
def test_no_notice_without_a_disputed_payment(period: EmploymentPeriod | None) -> None:
    """Hired before the vacancy, or paid nothing in January."""
    assert una_tantum_hire_issue(_context(period)) is None


def test_no_notice_for_a_clause_that_settles_it() -> None:
    """FIAIP pays a hire of the vacancy by the months: nothing to check."""
    context = _context(
        EmploymentPeriod(date(2025, 1, 1)), _FIAIP, "IV", date(2025, 9, 27)
    )
    assert una_tantum_hire_issue(context) is None


def _exit(hired: date, cause: TerminationCause | None = None) -> RunContext:
    period = EmploymentPeriod(hired, date(2026, 4, 30), ended_by=cause)
    return _context(period, "portieri-fabbricati-confedilizia", "A3", date(2026, 4, 27))


def test_an_exit_names_its_missing_cause() -> None:
    """Proprietari di fabbricati art. 147 c. 5: the balance after a dismissal."""
    issues = [i for i in una_tantum_issues(_exit(date(2020, 1, 1))) if i is not None]

    assert [(i.code, i.capability, i.fact, i.status) for i in issues] == [
        (
            "una_tantum_exit_cause_unknown",
            "una_tantum",
            "ended_by",
            CalculationStatus.INCOMPLETE,
        )
    ]
    assert issues[0].message == (
        "the installments still to come of the una tantum UT_2025 are due at the "
        "end of the employment for some ends only and that of the worker is not "
        "stated: the run pays none of them; state EmploymentPeriod.ended_by"
    )


def test_an_exit_that_changes_nothing_asks_for_no_cause() -> None:
    """A stated cause, or a hire after the vacancy, owed nothing."""
    stated = _exit(date(2020, 1, 1), TerminationCause.DISMISSAL)
    assert not any(una_tantum_issues(stated))
    assert not any(una_tantum_issues(_exit(date(2025, 11, 1))))
