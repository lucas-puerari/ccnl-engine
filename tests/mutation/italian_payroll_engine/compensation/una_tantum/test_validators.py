"""The notice of an una tantum paid whole to a hire of its vacancy.

Autoscuole, renewal of 18 November 2026, art. 50: 500 euro at level 4 in
January 2027, for the vacancy from 1 January 2024.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum import validators
from italian_payroll_engine.compensation.una_tantum.policies import installment_level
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
                roles=None,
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


def test_exit_notice_is_not_due_for_an_excluded_subsector() -> None:
    """The exit cause cannot change any balance for the excluded employer."""
    ctx = _exit(date(2020, 1, 1))
    raw = cast("SimpleNamespace", ctx)
    ccnl = ctx.contract.ccnl
    una = ccnl.parameters.una_tantum[0].model_copy(
        update={"excluded_subsectors": ("excluded",)}
    )
    raw.request.employer.subsector = "excluded"
    raw.contract.ccnl = ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update={"una_tantum": (una,)})}
    )
    assert validators._exit_issue(ctx) is None


@pytest.mark.parametrize(
    ("dated", "roles", "sector", "level", "expected"),
    [
        (True, frozenset(), "covered", "4", True),
        (True, frozenset({"earlier_service"}), "covered", "4", False),
        (False, None, "covered", "4", True),
        (False, frozenset(), "covered", "4", False),
        (True, None, "other", "4", False),
        (True, None, "covered", "5", False),
    ],
)
def test_role_notice_requires_a_payable_row_and_a_missing_role(
    monkeypatch: pytest.MonkeyPatch,
    dated: bool,
    roles: frozenset[str] | None,
    sector: str,
    level: str,
    expected: bool,
) -> None:
    """Only level 4 in the covered sector can claim the EUR 500 installment."""
    ctx = _context(EmploymentPeriod(date(2020, 1, 1)), level=level)
    raw = cast("SimpleNamespace", ctx)
    ccnl = ctx.contract.ccnl
    una = ccnl.parameters.una_tantum[0]
    installment = una.installments[0].model_copy(
        update={
            "required_role": "earlier_service",
            "paid_in": date(2027, 1, 1) if dated else None,
            "amounts": {},
            "subsector_amounts": {"covered": {"4": Decimal(500)}},
        }
    )
    una = una.model_copy(
        update={"subsectors": ("covered",), "installments": (installment,)}
    )
    raw.contract.ccnl = ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update={"una_tantum": (una,)})}
    )
    raw.request.roles, raw.request.employer.subsector = roles, sector
    selection = Mock(wraps=installment_level)
    monkeypatch.setattr(validators, "installment_level", selection)
    issue = validators._role_issue(ctx)
    if expected:
        selection.assert_called_once_with(ctx.request, ctx.contract.ccnl, una)
        assert issue is not None
        assert (issue.code, issue.capability, issue.fact) == (
            "una_tantum_required_role_missing",
            "una_tantum",
            "roles",
        )
    else:
        assert issue is None


def test_due_payment_can_need_both_subsector_and_reduced_months() -> None:
    """The €500 table is not usable before both missing facts are stated."""
    ctx = _context(EmploymentPeriod(date(2020, 1, 1)))
    raw = cast("SimpleNamespace", ctx)
    ccnl = ctx.contract.ccnl
    una = ccnl.parameters.una_tantum[0]
    installment = una.installments[0].model_copy(
        update={
            "amounts": {},
            "subsector_amounts": {"covered": {"4": Decimal(500)}},
        }
    )
    una = una.model_copy(
        update={
            "whole_in_service": False,
            "period_reductions": True,
            "installments": (installment,),
        }
    )
    raw.contract.ccnl = ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update={"una_tantum": (una,)})}
    )
    sector, reductions, *_ = una_tantum_issues(ctx)
    assert sector is not None
    assert reductions is not None
    assert (sector.fact, reductions.fact) == ("subsector", "una_tantum_reduced_months")
    assert (reductions.capability, reductions.status) == (
        "una_tantum",
        CalculationStatus.INCOMPLETE,
    )
