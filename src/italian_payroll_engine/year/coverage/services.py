"""Split the runs of a competence year into those the bundle can compute."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import month_change
from italian_payroll_engine.errors import MissingRuleError, UnknownLevelError
from italian_payroll_engine.period.context.agreement.hire_day.rules import reading_day
from italian_payroll_engine.year.competence.run.services import run_request
from italian_payroll_engine.year.coverage.models import UncoveredRun

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.run.models import RunKind
    from italian_payroll_engine.year.payment.services import PlannedPayment

__all__ = ["split_covered"]

_FEATURE = "base_salary"


def split_covered(
    ccnl: CCNL,
    payments: tuple[PlannedPayment, ...],
) -> tuple[tuple[PlannedPayment, ...], tuple[UncoveredRun, ...]]:
    """Return the payments whose pay tables are in force, and the others.

    The base salary of the level is the first rule every run reads (see
    :func:`~italian_payroll_engine.period.context.agreement.services.load_contract`),
    and the seniority amount of the level the next one when the employment
    states a seniority: a run whose competence date has no value of either
    cannot be computed.  Such a run is set aside, so that the year computes
    its other runs on a withholding schedule without it.  When no payment
    is in force, the :class:`~italian_payroll_engine.errors.MissingRuleError` of the
    first one is
    raised.

    Returns:
        The payments to compute, in their order, and the runs set aside.

    An unknown level raises :class:`~italian_payroll_engine.errors.UnknownLevelError`.
    """
    covered: list[PlannedPayment] = []
    uncovered: list[UncoveredRun] = []
    for planned in payments:
        request = run_request(
            planned.plan,
            planned.year_plan,
            planned.run,
            planned.payment,
            PeriodState.zero(),
            None,
        )
        codes = _levels(request, ccnl, planned.payment.run_id.kind)
        try:
            for code in codes:
                _check_level(
                    ccnl,
                    code,
                    request.seniority is not None,
                    (planned.payment.competence, request.employment_period),
                )
        except MissingRuleError as error:
            uncovered.append(UncoveredRun.of(planned.payment, error))
        else:
            covered.append(planned)
    if not covered:
        raise uncovered[0].error
    return tuple(covered), tuple(uncovered)


def _levels(
    request: PeriodCalculationRequest, ccnl: CCNL, kind: RunKind
) -> tuple[str, ...]:
    """Return the levels the run of ``request`` prices.

    Returns:
        The distinct levels of the stretches of a month paid by stretches;
        else the level before a promotion inside the month and the level of
        the run; else the level of the run.
    """
    if request.month_segments:
        return tuple(dict.fromkeys(s.level_code for s in request.month_segments))
    change = month_change(request, ccnl, kind)
    if change is None:
        return (request.level_code,)
    return (change.from_level, request.level_code)


def _check_level(
    ccnl: CCNL,
    code: str,
    seniority_stated: bool,
    month: tuple[date, EmploymentPeriod | None],
) -> None:
    """Check the same level and seniority series used by the payslip.

    The series are read on the day the run reads them: the first of the
    month, or the hire day of a level whose table starts inside it
    (:func:`~italian_payroll_engine.period.context.agreement.hire_day.rules.reading_day`).

    Raises:
        UnknownLevelError: When the level is absent.
    """
    try:
        level = ccnl.level_by_code(code)
    except ValueError:
        raise UnknownLevelError(code, ccnl.meta.ccnl_id) from None
    first, period = month
    day = reading_day(first, level, period)
    series = [(_FEATURE, level.base_salary)]
    seniority = ccnl.parameters.seniority_increments.amount_by_level.get(code)
    if seniority_stated and seniority is not None:
        series.append(("seniority", seniority))
    for feature, values in series:
        with rule_scope(ruleset=ccnl.meta.ccnl_id, feature=feature):
            values.value_at(day)
