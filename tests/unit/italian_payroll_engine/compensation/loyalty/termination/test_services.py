"""Closing awards differ by agreement, qualifying cause and run timing."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
from italian_payroll_engine.compensation.loyalty.rules import LoyaltySettlement
from italian_payroll_engine.compensation.loyalty.termination.services import (
    _months_since,
    closing_award,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_CNA = "edilizia-artigianato-cna"
_SUGAR = "alimentari-federalimentare"
_AGRI = "consorzi-agrari-assocap"
_MARCH_END = date(2026, 3, 31)


@pytest.mark.parametrize(
    ("anniversary", "ended", "months"),
    [
        (date(2026, 3, 1), date(2026, 8, 30), 5),
        (date(2026, 3, 1), date(2026, 8, 31), 6),
        (date(2026, 7, 1), date(2026, 12, 30), 5),
        (date(2026, 7, 1), date(2026, 12, 31), 6),
        (date(2026, 1, 31), date(2026, 2, 26), 0),
        (date(2026, 1, 31), date(2026, 2, 27), 1),
        (date(2028, 1, 31), date(2028, 2, 27), 0),
        (date(2028, 1, 31), date(2028, 2, 28), 1),
        (date(2028, 1, 31), date(2028, 2, 29), 1),
        (date(2028, 2, 29), date(2028, 8, 27), 5),
        (date(2028, 2, 29), date(2028, 8, 28), 6),
    ],
)
def test_whole_months_include_the_last_day_of_service(
    anniversary: date, ended: date, months: int
) -> None:
    """Month boundaries clamp to short February; the day before is worked."""
    assert _months_since(anniversary, ended) == months


def _context(
    slug: str,
    level: str,
    period: EmploymentPeriod,
    month: int,
    *,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    already_closed: bool = False,
    repository: BundledKnowledgeRepository | None = None,
) -> RunContext:
    """Resolve a termination context with or without a closed regular run.

    Returns:
        The run context supplying valuation and closing facts.
    """
    opening = PeriodState(
        accrual=EmploymentAccrualState(
            competence_runs=(PayrollRun.regular(2026, month).identifier,)
            if already_closed
            else ()
        )
    )
    return build_context(
        PeriodCalculationRequest(
            ccnl_id=slug,
            level_code=level,
            category=category,
            employment_period=period,
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            employer=EmployerProfile(
                headcount=Headcount(20),
                subsector="saccarifero" if slug == _SUGAR else None,
            ),
            opening_state=opening,
            roles=frozenset(),
            run=PayrollRun(run_kind=RunKind.TERMINATION, year=2026, month=month),
        ),
        repository if repository is not None else bundled_repository(),
        bundled_policies(),
    )


class _HourlyAwardTable(BundledKnowledgeRepository):
    """A controlled agreement whose hourly divisor table has a gap on 31 March."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        """Load the agreement with a controlled general hourly divisor.

        Returns:
            The agreement with a divisor known at competence but not at closing.
        """
        contract = super().load_ccnl(ccnl_id)
        divisor = TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 1, 1), valid_until=_MARCH_END, value=_D(174)
                ),
                ValidityPeriod(
                    valid_from=_MARCH_END,
                    valid_until=None,
                    gap_kind=SalaryGapKind.MISSING,
                ),
            )
        )
        assert contract.work_rules is not None
        sectors = {
            code: rules.model_copy(update={"hourly_divisor_by_category": {}})
            for code, rules in contract.work_rules.subsector_rules.items()
        }
        return contract.model_copy(
            update={
                "parameters": contract.parameters.model_copy(
                    update={"hourly_divisor": divisor}
                ),
                # The 174 of the sugar industry would stand for the missing one.
                "work_rules": contract.work_rules.model_copy(
                    update={"subsector_rules": sectors}
                ),
            }
        )


@pytest.mark.parametrize("early", [True, False])
def test_a_closing_award_cannot_invent_an_unknown_hourly_rate(*, early: bool) -> None:
    """An otherwise vested hourly closing award needs the divisor on the last day."""
    cause = TerminationCause.DEATH if early else TerminationCause.DISMISSAL
    hire = date(2001, 4, 15) if early else date(2000, 9, 15)
    period = EmploymentPeriod(
        hire,
        _MARCH_END,
        ended_by=cause,
        disciplinary_dismissal=None if early else False,
    )
    ctx = _context(
        _SUGAR,
        "6",
        period,
        3,
        category=WorkerCategory.OPERAIO,
        repository=_HourlyAwardTable(),
    )
    source = ctx.contract.ccnl.parameters.loyalty_premium
    assert source is not None
    facts = source.model_dump()
    if not early:
        facts.update(recurrence="annual", dismissal_pro_rata=True, early_hours={})
    known = LoyaltyPremium.model_validate(facts)
    missing = LoyaltyPremium.model_validate({**facts, "hourly_divisor": None})

    paid = closing_award(ctx, known, period)
    # Sugar level 6 monthly normal pay is 1,750.86. Punto 25 gives 8 hours
    # per full year; the controlled annual clause instead gives six twelfths
    # of 200 hours at the same rate (the full award rounds to 2,012.48).
    assert paid.amount == _D("1931.98" if early else "1006.24")
    assert closing_award(ctx, missing, period) == LoyaltySettlement()


def _close(ctx: RunContext) -> LoyaltySettlement:
    """Choose the agreement's closing rule for the resolved employment.

    Returns:
        The settlement of the closing award alone.
    """
    clause = ctx.contract.ccnl.parameters.loyalty_premium
    period = ctx.request.employment_period
    assert clause is not None
    assert period is not None
    return closing_award(ctx, clause, period)


@pytest.mark.parametrize(
    ("day", "months", "amount"),
    [
        (13, 5, "1151.49"),
        (14, 6, "1381.79"),
        (15, 6, "1381.79"),
        (16, 6, "1381.79"),
    ],
)
def test_cna_nondisciplinary_dismissal_pays_only_completed_twelfths(
    day: int, months: int, amount: str
) -> None:
    """Art. 65: €2763.57 times 5/12 or 6/12; the sixth month completes on Oct 14."""
    period = EmploymentPeriod(
        date(2000, 4, 15),
        date(2026, 10, day),
        ended_by=TerminationCause.DISMISSAL,
        disciplinary_dismissal=False,
    )
    result = _close(_context(_CNA, "7", period, 10))
    assert result.amount == _D(amount)
    (decision,) = result.decisions
    assert decision.reason_code == "loyalty_dismissal_twelfths"
    assert decision.inputs == {
        "whole_months": str(months),
        "annual_award": _D("2763.57"),
    }


@pytest.mark.parametrize(
    ("hired", "months"),
    [
        (date(2005, 4, 15), 6),
        (date(2006, 4, 15), 6),
        (date(2007, 4, 15), 0),
    ],
)
def test_cna_rejects_twelfths_before_the_twentieth_anniversary(
    hired: date, months: int
) -> None:
    """Art. 65: 19 completed years at the preceding anniversary earns no twelfths."""
    period = EmploymentPeriod(
        hired,
        date(2026, 10, 15),
        ended_by=TerminationCause.DISMISSAL,
        disciplinary_dismissal=False,
    )
    result = _close(_context(_CNA, "7", period, 10))
    if months:
        (decision,) = result.decisions
        assert decision.inputs["whole_months"] == "6"
        assert result.amount == _D("1381.79")
    else:
        assert result == LoyaltySettlement()


def test_cna_termination_does_not_repeat_the_closed_regular_runs_twelfths() -> None:
    """The award would vest on October 15, but the regular October run closed it."""
    period = EmploymentPeriod(
        date(2000, 4, 15),
        date(2026, 10, 15),
        ended_by=TerminationCause.DISMISSAL,
        disciplinary_dismissal=False,
    )
    assert (
        _close(_context(_CNA, "7", period, 10, already_closed=True))
        == LoyaltySettlement()
    )


def test_cna_needs_the_disciplinary_fact_when_the_award_has_vested() -> None:
    """A dismissal alone does not establish entitlement to the vested twelfths."""
    period = EmploymentPeriod(
        date(2000, 4, 15), date(2026, 10, 15), ended_by=TerminationCause.DISMISSAL
    )
    result = _close(_context(_CNA, "7", period, 10))
    assert result.amount == 0
    assert not result.items
    (issue,) = result.issues
    assert issue.code == "loyalty_disciplinary_dismissal_unknown"
    assert issue.fact == "disciplinary_dismissal"
    assert issue.blocks


@pytest.mark.parametrize(
    ("cause", "incapacity", "fact", "paid"),
    [
        (None, None, "ended_by", False),
        (TerminationCause.DISMISSAL, None, "permanent_incapacity", False),
        (TerminationCause.DISMISSAL, False, None, False),
        (TerminationCause.DISMISSAL, True, None, True),
        (TerminationCause.DEATH, None, None, True),
    ],
)
def test_sugar_early_award_is_only_for_death_or_permanent_incapacity(
    cause: TerminationCause | None,
    incapacity: bool | None,
    fact: str | None,
    paid: bool,
) -> None:
    """Punto 25: 24 whole years x 8 hours x €1750.86 / 174 gives €1931.98."""
    period = EmploymentPeriod(
        date(2001, 4, 15), _MARCH_END, ended_by=cause, permanent_incapacity=incapacity
    )
    award = _close(_context(_SUGAR, "6", period, 3, category=WorkerCategory.OPERAIO))
    if fact is not None:
        assert award.amount == 0
        assert not award.items
        (issue,) = award.issues
        assert issue.code == f"loyalty_{fact}_unknown"
        assert issue.fact == fact
        assert issue.blocks
        assert issue.status is CalculationStatus.INCOMPLETE
    elif not paid:
        assert award == LoyaltySettlement()
    else:
        assert award.amount == _D("1931.98")
        (decision,) = award.decisions
        assert decision.reason_code == "loyalty_early_ratei"
        assert decision.inputs == {"whole_years": "24", "hours": "8"}
        assert not award.issues


@pytest.mark.parametrize(
    ("started", "ended", "closed"),
    [
        (date(2001, 4, 15), _MARCH_END, True),
        (date(2001, 4, 15), date(2026, 2, 28), False),
        (date(2001, 3, 31), _MARCH_END, False),
        (date(2025, 4, 1), _MARCH_END, True),
        (date(2025, 4, 2), _MARCH_END, False),
    ],
)
def test_sugar_run_cannot_pay_ratei_twice_or_outside_the_service_window(
    started: date,
    ended: date,
    closed: bool,
) -> None:
    """Only the first closing run can pay, after one and before 25 whole years."""
    period = EmploymentPeriod(started, ended, ended_by=TerminationCause.DEATH)
    ctx = _context(
        _SUGAR, "6", period, 3, category=WorkerCategory.OPERAIO, already_closed=closed
    )
    assert _close(ctx) == LoyaltySettlement()


def test_agricultural_consortium_selects_the_twenty_first_year_early_exit_tier() -> (
    None
):
    """Consorzi art. 43 c. 2 grants two months after 20 years, not twelfths."""
    period = EmploymentPeriod(
        date(1997, 6, 1),
        _MARCH_END,
        ended_by=TerminationCause.MUTUAL_AGREEMENT,
        uninterrupted_service_started_on=date(2005, 6, 1),
    )
    result = _close(_context(_AGRI, "3", period, 3))
    (item,) = result.items
    (decision,) = result.decisions
    assert item.quantity == _D(2)
    assert decision.reason_code == "loyalty_early_exit"
    assert decision.inputs == {"whole_years": "20", "months": "2"}
