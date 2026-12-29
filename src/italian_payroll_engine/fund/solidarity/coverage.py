"""Employer and employee eligibility for a conditional solidarity fund."""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import FixedTerm
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.fund.solidarity.models import SolidarityFund
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.regime.models import EmployerActivity

__all__ = [
    "covered_fund",
    "fund_covers",
    "outside_cigo",
    "permanent_amount",
    "solidarity_coverage_issue",
]

_ZERO = Decimal(0)
_MONTHLY = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


def fund_covers(fund: SolidarityFund | None, request: PeriodCalculationRequest) -> bool:
    """Whether a fund in place of the FIS charges the worker of ``request``.

    Returns:
        False for a fixed term or an executive of a fund that charges only
        the permanent workers; True otherwise.
    """
    if fund is None or not fund.wage_integration_permanent_only:
        return True
    if isinstance(request.contract_type, FixedTerm):
        return False
    return request.category != WorkerCategory.DIRIGENTE


def outside_cigo(ccnl: CCNL, activity: EmployerActivity | None) -> CCNL:
    """Return ``ccnl`` without its fund when the employer's activity is under the CIGO.

    D.Lgs. 148/2015 art. 10 c. 1 puts "m) imprese industriali e artigiane
    dell'edilizia e affini" and "o) imprese artigiane che svolgono attività
    di escavazione e di lavorazione di materiali lapidei" under the CIGO;
    the funds of art. 26 c. 1 are "per i settori che non rientrano
    nell'ambito di applicazione del Titolo I", those of art. 27 their
    alternative (the FSBA of the artigianato).

    Returns:
        ``ccnl`` unchanged when ``activity`` is ``None``, the employer being out
        of the CIGO; else a copy with no ``solidarity_fund``.
    """
    if activity is None:
        return ccnl
    params = ccnl.parameters.model_copy(update={"solidarity_fund": None})
    return ccnl.model_copy(update={"parameters": params})


def covered_fund(ctx: RunContext) -> SolidarityFund | None:
    """Withhold a fund that needs unconfirmed employer eligibility.

    Returns:
        The agreement's fund only when employer coverage is confirmed or
        the fund is unconditional.
    """
    fund = ctx.contract.ccnl.parameters.solidarity_fund
    if fund is not None and fund.requires_employer_coverage:
        return fund if ctx.request.employer.solidarity_fund_covered is True else None
    return fund


def permanent_amount(ctx: RunContext) -> Decimal:
    """Return the fixed monthly amount of the fund the run owes for the worker.

    D.I. 103594/2019 art. 9 c. 4 charges it "per dodici mensilità per
    ciascun dipendente a tempo indeterminato non in prova": on the monthly
    runs of a permanent worker or an apprentice (a permanent contract,
    D.Lgs. 81/2015 art. 41 c. 1) out of the probation on the last day of
    the month, whole whatever the hours or the days employed; an executive
    only when the fund covers them.

    Returns:
        ``SolidarityFund.permanent_monthly`` when it is owed, else zero.
    """
    fund = covered_fund(ctx)
    amount = None if fund is None else fund.permanent_monthly
    if fund is None or amount is None or ctx.run_kind not in _MONTHLY:
        return _ZERO
    request = ctx.request
    executive = ctx.worker_category == WorkerCategory.DIRIGENTE
    if isinstance(request.contract_type, FixedTerm) or (
        executive and not fund.covers_executives
    ):
        return _ZERO
    period = request.employment_period
    probation = None if period is None else period.probation_until
    year, month = ctx.cp.year, ctx.cp.month
    last = date(year, month, calendar.monthrange(year, month)[1])
    return amount if probation is None or probation < last else _ZERO


def solidarity_coverage_issue(ctx: RunContext) -> CalculationIssue | None:
    """Report unknown employer eligibility for a fund on permanent non-executives.

    Returns:
        A missing-fact blocker only when the fund could charge this worker.
    """
    fund = ctx.contract.ccnl.parameters.solidarity_fund
    if fund is None or not fund.requires_employer_coverage:
        return None
    if ctx.request.employer.solidarity_fund_covered is not None:
        return None
    if isinstance(ctx.request.contract_type, FixedTerm) and not fund.covers_fixed_term:
        return None
    if ctx.worker_category == WorkerCategory.DIRIGENTE and not fund.covers_executives:
        return None
    return CalculationIssue(
        code="missing_fact",
        message="Employer solidarity fund coverage is unknown; "
        "its ordinary contribution is withheld.",
        status=CalculationStatus.INCOMPLETE,
        fact="solidarity_fund_covered",
        capability="inps_employer",
    )
