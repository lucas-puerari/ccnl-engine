"""Art. 65 CNA closing runs: EUR 2,763.57 x 5/12 = EUR 1,151.49.

The 15 April anniversary through 14 October contains five completed months;
the sixth month is incomplete. Before this change the termination award was zero.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast
from unittest.mock import patch

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
from italian_payroll_engine.compensation.loyalty.termination.services import (
    _anniversary,
    dismissal_award,
    early_award,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.mutation.italian_payroll_engine.compensation.loyalty.test_rules import (
    _context,
)

if TYPE_CHECKING:
    from types import SimpleNamespace

    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("edilizia-artigianato-cna")


def _run(
    cause: TerminationCause | None = TerminationCause.DISMISSAL,
    disciplinary: bool | None = False,
    *,
    ended: date = date(2026, 10, 14),
    started: date = date(2000, 4, 15),
    run_month: int | None = None,
    open_employment: bool = False,
    case: NaspiCase | None = None,
) -> PeriodResult:
    month = ended.month if run_month is None else run_month
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(ended.year, month),
            payment_date=date(ended.year, month, 27),
            ccnl_id="edilizia-artigianato-cna",
            level_code="7",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            employment_period=EmploymentPeriod(
                started_on=started,
                ended_on=None if open_employment else ended,
                ended_by=cause,
                disciplinary_dismissal=disciplinary,
                naspi_case=case,
            ),
            run=PayrollRun(run_kind=RunKind.TERMINATION, year=ended.year, month=month),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _awards(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == "loyalty_premium_earning"]


def test_dismissal_pays_five_whole_twelfths_not_six() -> None:
    """EUR 2,763.57 normal monthly pay x 5 / 12 = EUR 1,151.49, not zero."""
    result = _run()
    assert _awards(result) == [Decimal("1151.49")]
    (decision,) = (
        d for d in result.decisions if d.reason_code == "loyalty_dismissal_twelfths"
    )
    assert decision.inputs["whole_months"] == "5"
    assert decision.inputs["annual_award"] == Decimal("2763.57")
    assert decision.amount == Decimal("1151.49")
    assert decision.capability == "base_salary"
    assert decision.source is not None
    assert decision.source.section is not None
    assert "Art. 65" in decision.source.section


def test_resignation_and_disciplinary_dismissal_pay_zero() -> None:
    """Same EUR 2,763.57 base: resignation and disciplinary dismissal owe EUR 0."""
    assert _awards(_run(TerminationCause.RESIGNATION, None)) == []
    assert _awards(_run(disciplinary=True)) == []


def test_a_protected_resignation_pays_the_twelfths_of_a_dismissal() -> None:
    """D.Lgs. 151/2001 art. 55 c. 1: the same EUR 1,151.49 as a dismissal."""
    result = _run(
        TerminationCause.RESIGNATION, None, case=NaspiCase.PROTECTED_MATERNITY
    )
    assert _awards(result) == [Decimal("1151.49")]
    assert (
        _awards(_run(TerminationCause.RESIGNATION, None, case=NaspiCase.ORDINARY)) == []
    )
    assert _awards(_run(disciplinary=True, case=NaspiCase.ORDINARY)) == []
    mutual = _run(TerminationCause.MUTUAL_AGREEMENT, None, case=NaspiCase.ORDINARY)
    assert _awards(mutual) == []


@pytest.mark.parametrize(
    ("cause", "disciplinary", "fact"),
    [
        (None, None, "ended_by"),
        (TerminationCause.DISMISSAL, None, "disciplinary_dismissal"),
    ],
)
def test_missing_closing_fact_blocks_award(
    cause: TerminationCause | None, disciplinary: bool | None, fact: str
) -> None:
    """Potential EUR 1,151.49 is blocked, never assumed to be payable."""
    result = _run(cause, disciplinary)
    assert _awards(result) == []
    (issue,) = (i for i in result.issues if i.code == f"loyalty_{fact}_unknown")
    assert issue.fact == fact
    assert issue.status is CalculationStatus.INCOMPLETE


def test_previous_anniversary_must_have_vested_and_month_must_complete() -> None:
    """Without a previous qualifying award, or a full month, pay EUR 0."""
    assert _awards(_run(started=date(2007, 4, 15))) == []
    assert _awards(_run(ended=date(2026, 4, 30))) == []


def test_previous_year_anniversary_and_only_closing_month() -> None:
    """A March end counts whole months since last April, not the next April."""
    march = _run(ended=date(2026, 3, 14))
    assert len(_awards(march)) == 1
    assert _awards(_run(run_month=9)) == []


def test_no_last_day_does_not_invent_a_dismissal_award() -> None:
    """An employment without an end date owes no termination twelfths."""
    assert _awards(_run(None, None, open_employment=True)) == []


def test_unknown_monthly_wage_does_not_invent_twelfths() -> None:
    """An unpriced annual award cannot imply a pro-rated monetary amount."""
    with patch(
        "italian_payroll_engine.compensation.loyalty.termination.services._award_amount",
        return_value=None,
    ):
        assert _awards(_run()) == []


def _dated_divisor(effective: date) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2025, 1, 1), valid_until=effective, value=Decimal(100)
            ),
            ValidityPeriod(valid_from=effective, valid_until=None, value=Decimal(200)),
        )
    )


@pytest.mark.parametrize(
    ("end", "expected"),
    [
        (date(2026, 1, 14), 0),
        (date(2026, 1, 15), 10),
        (date(2025, 12, 15), 0),
    ],
)
def test_first_completed_twelfth_prices_the_hour_at_exit(
    end: date, expected: int
) -> None:
    """Dec 15 through Jan 15 is one month; 12 h x (2000/200) / 12 = 10."""
    hire = date(2004 if end.month == 12 else 2005, 12, 15)
    ctx = cast("SimpleNamespace", _context(end.month, hire, year=end.year))
    clause = ctx.contract.ccnl.parameters.loyalty_premium
    clause.manual_hours = Decimal(12)
    clause.dismissal_pro_rata = True
    clause.hourly_divisor = None
    ctx.worker_category = WorkerCategory.OPERAIO
    ctx.contract.ccnl.parameters.hourly_divisor = _dated_divisor(date(2026, 1, 15))
    period = EmploymentPeriod(
        hire, end, ended_by=TerminationCause.DISMISSAL, disciplinary_dismissal=False
    )
    award = dismissal_award(cast("RunContext", ctx), clause, period)
    assert award.amount == expected
    if expected:
        (item,) = award.items
        (entry,) = award.entries
        (decision,) = award.decisions
        assert item.quantity == Decimal(1) / 12
        assert entry.policy_decision_id is not None
        assert award.taxed == (True, True, True)
        assert (decision.rule_version, decision.capability) == ("2026", "base_salary")
    else:
        assert award.items == ()


def test_leap_hire_anniversary_is_the_last_day_of_february() -> None:
    """The last day of the short February stands for the 29th."""
    assert _anniversary(date(2000, 2, 29), 2026) == date(2026, 2, 28)


@pytest.mark.parametrize(("day", "expected"), [(30, 0), (31, 80)])
def test_early_award_first_full_year_and_hourly_rate_day(
    day: int, expected: int
) -> None:
    """One calendar year ending Dec 31 earns 8 h at EUR 2000/200 = EUR 80."""
    hire = date(2025, 1, 1)
    end = date(2025, 12, day)
    ctx = cast("SimpleNamespace", _context(12, hire, year=2025))
    ctx.worker_category = WorkerCategory.OPERAIO
    ctx.contract.ccnl.parameters.hourly_divisor = _dated_divisor(date(2025, 12, 31))
    clause = LoyaltyPremium.model_validate({
        "service_years": 25,
        "recurrence": "once",
        "categories": ["operaio"],
        "manual_hours": 200,
        "early_hours": {"operaio": 8},
        "provenance": {"status": "missing"},
    })
    period = EmploymentPeriod(hire, end, ended_by=TerminationCause.DEATH)
    award = early_award(cast("RunContext", ctx), clause, period)
    assert award.amount == expected
    if expected:
        (item,) = award.items
        assert (item.quantity, item.kind) == (Decimal(1), "bonus_earning")
        assert award.taxed == (True, False, True)
    else:
        assert award.items == ()


def test_disciplinary_fact_is_only_valid_on_dismissal() -> None:
    """A resignation cannot supply a disciplinary dismissal indicator."""
    with pytest.raises(InvalidInputError, match="applies only to a dismissal"):
        EmploymentPeriod(
            started_on=date(2000, 4, 15),
            ended_on=date(2026, 10, 14),
            ended_by=TerminationCause.RESIGNATION,
            disciplinary_dismissal=False,
        )
