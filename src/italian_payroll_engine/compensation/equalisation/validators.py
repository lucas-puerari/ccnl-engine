"""The facts an elemento perequativo of the run leaves open.

- The days of employment, which decide whether the element is owed and for
  how many months (``Employment.employment_period``): without them the run
  pays none and says so.
- The pay above the CCNL of the year before, which reduces the element
  "fino a concorrenza" (``PriorYearTaxFacts.pay_above_ccnl``).
- The unpaid absence days of the year before, for an element paid in
  proportion to the days worked (``PriorYearTaxFacts.unpaid_absence_days``,
  Turismo art. 13 c. 5).
- The months of the year before lost to an absence the clause does not
  protect (``PriorYearTaxFacts.unprotected_absence_months``,
  Telecomunicazioni art. 56 c. 3): not stated, none is lost, with a notice.
- How the employer settles a guarantee element (``EmployerProfile.options``
  ``guarantee_element``): without a stated choice it is paid in cash, with
  a notice (Turismo art. 13 cc. 10, 11 and 13).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.equalisation.rules import owed_elements
from italian_payroll_engine.compensation.equalisation.share.rules import served
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employer.option.models import GUARANTEE
from italian_payroll_engine.employer.option.rules import OPTIONS_FACT

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.equalisation.models import (
        EqualisationElement,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["equalisation_issues"]


def equalisation_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the issues of the elements the run owes.

    Returns:
        The employment period, the pay above the CCNL, the unpaid absence
        days and the guarantee option issues, each ``None`` when not raised;
        none while the firm does not say whether it has second-level pay,
        which is asked first.
    """
    request = ctx.request
    due = owed_elements(request, ctx.contract.ccnl, ctx.run_kind)
    owed = [e for e in due if served(e, request, ctx.run_kind)]
    notices = (*_qualifying_pay_notice(owed, ctx), *_lost_months_notice(owed, ctx))
    if request.employer.second_level_premium is None:
        return (None, None, None, None, *notices)
    return (
        _service(due, ctx),
        _pay_above(owed, ctx),
        _unpaid_days(owed, ctx),
        _option(owed, ctx),
        *notices,
    )


def _qualifying_pay_notice(
    owed: list[EqualisationElement], ctx: RunContext
) -> tuple[CalculationIssue, ...]:
    """Explain when the gross guarantee is paid without a known offset.

    Returns:
        A non-blocking notice for an entitled worker whose qualifying pay is unstated.
    """
    if ctx.request.qualifying_second_level_paid is not None:
        return ()
    if not any(element.second_level_paid_fact for element in owed):
        return ()
    return (
        CalculationIssue(
            code="equalisation_qualifying_pay_unstated",
            capability="base_salary",
            message=(
                "The guarantee is paid without an offset. State the amount under "
                "the implementing company agreement in "
                "PeriodFacts.qualifying_second_level_paid; "
                "state zero if none applies."
            ),
            fact="qualifying_second_level_paid",
            status=CalculationStatus.PROVISIONAL,
            blocks=False,
        ),
    )


def _lost_months_notice(
    owed: list[EqualisationElement], ctx: RunContext
) -> tuple[CalculationIssue, ...]:
    """Explain when every month of the year before is taken as served.

    Returns:
        A non-blocking notice for an element that leaves out the months of an
        unprotected absence, when the request does not state them.
    """
    if ctx.request.prior_year.unprotected_absence_months is not None:
        return ()
    codes = [e.code for e in owed if e.protected_months_only]
    if not codes:
        return ()
    return (
        CalculationIssue(
            code="unprotected_absence_months_unknown",
            capability="base_salary",
            message=(
                f"the element ({', '.join(codes)}) has a twelfth for each month "
                "worked in the year before, and a month with at most 15 days of "
                "work for an absence the clause does not protect is not one: the "
                "run takes every month as worked; state "
                "PriorYearTaxFacts.unprotected_absence_months"
            ),
            fact="unprotected_absence_months",
            status=CalculationStatus.PROVISIONAL,
            blocks=False,
        ),
    )


def _service(
    due: tuple[EqualisationElement, ...], ctx: RunContext
) -> CalculationIssue | None:
    if ctx.request.employment_period is not None or not due:
        return None
    return CalculationIssue(
        code="equalisation_service_unknown",
        capability="base_salary",
        message=(
            f"the element ({', '.join(e.code for e in due)}) falls due in this run "
            "for the months of service of its year, which the request does not "
            "state: nothing is paid for it; state Employment.employment_period"
        ),
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.CONDITION,
    )


def _pay_above(
    owed: list[EqualisationElement], ctx: RunContext
) -> CalculationIssue | None:
    if ctx.request.prior_year.pay_above_ccnl is not None:
        return None
    codes = [e.code for e in owed if e.deduct_individual]
    if not codes:
        return None
    return CalculationIssue(
        code="pay_above_ccnl_unknown",
        capability="base_salary",
        message=(
            f"the elemento perequativo ({', '.join(codes)}) is reduced by the pay "
            "above the CCNL of the year before, which the request does not state: "
            "the amount shown reads the individual elements; state "
            "PriorYearTaxFacts.pay_above_ccnl"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="pay_above_ccnl",
    )


def _unpaid_days(
    owed: list[EqualisationElement], ctx: RunContext
) -> CalculationIssue | None:
    if ctx.request.prior_year.unpaid_absence_days is not None:
        return None
    codes = [e.code for e in owed if e.worked_days]
    if not codes:
        return None
    return CalculationIssue(
        code="unpaid_absence_days_unknown",
        capability="base_salary",
        message=(
            f"the element ({', '.join(codes)}) is paid in proportion to the days "
            "worked in the year before, less its unpaid absence days, which the "
            "request does not state: the amount shown counts every day of "
            "employment; state PriorYearTaxFacts.unpaid_absence_days"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="unpaid_absence_days",
    )


def _option(
    owed: list[EqualisationElement], ctx: RunContext
) -> CalculationIssue | None:
    if GUARANTEE in ctx.request.employer.options:
        return None
    codes = [e.code for e in owed if e.employer_option]
    if not codes:
        return None
    return CalculationIssue(
        code="guarantee_element_settlement_unstated",
        capability="base_salary",
        message=(
            f"the element ({', '.join(codes)}) is paid in cash: it is owed when "
            "the unions presented an integrative platform and no agreement was "
            "made by its deadline, a company or territorial agreement may turn "
            "it into welfare and the signatories may exempt a firm in crisis; "
            f"state EmployerProfile.options[{GUARANTEE!r}] (cash, welfare or "
            "not_due)"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=OPTIONS_FACT,
        blocks=False,
    )
