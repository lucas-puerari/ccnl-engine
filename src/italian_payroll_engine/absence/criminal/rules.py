"""Price a named precautionary suspension without changing ordinary absence gates."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

REASON = "criminal_case_suspension"


def named(event: AbsenceEvent, terms: HourlyTerms) -> bool:
    """Whether the event asks for an agreement's criminal suspension clause.

    Returns:
        Whether a named rule is present for the absence.
    """
    work = None if terms.ccnl is None else terms.ccnl.work_rules
    return (
        event.reason == REASON
        and work is not None
        and work.criminal_suspension is not None
    )


def _notice(code: str, message: str, work: CCNLWorkRules) -> CalculationIssue:
    """Describe a fact not settled by the signed pay clause.

    Returns:
        A nonblocking notice with the rule's source.
    """
    rule = work.criminal_suspension
    assert rule is not None
    return CalculationIssue(
        code=code,
        capability="absence",
        message=message,
        status=CalculationStatus.PROVISIONAL,
        source=rule.provenance.location,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def suspension_share(
    event: AbsenceEvent, employed: tuple[date, date] | None
) -> tuple[Decimal, int]:
    """Use a whole quota for a whole employed month, otherwise the day quota.

    Returns:
        The share of the month and number of overlapping calendar days.
    """
    if employed is None:
        return Decimal(0), 0
    count = sum(employed[0] <= day <= employed[1] for day in event.days)
    if count == (employed[1] - employed[0]).days + 1:
        return Decimal(1), count
    return min(Decimal(count), Decimal(30)) / Decimal(30), count


def _accrual_reading(terms: HourlyTerms) -> str:
    """Describe the thirteenth rateo at the agreement's stated share.

    Returns:
        The nonblocking reading of the suspended employment period.
    """
    clause = (
        None if terms.ccnl is None else terms.ccnl.parameters.thirteenth_reduced_pay
    )
    opening = (
        "The thirteenth rateo is reduced in proportion to pay; "
        if clause is not None and clause.enabled
        else "The pay clause does not settle thirteenth: its ratei continue; "
    )
    return (
        opening + "leave continues while employment remains in force; TFR counts "
        "actual remuneration, not notional full salary "
        "(art. 2120 cc. 1 and 3 c.c.)."
    )


def price(
    event: AbsenceEvent, terms: HourlyTerms
) -> tuple[AbsenceEvent, tuple[CalculationDecision, ...], tuple[CalculationIssue, ...]]:
    """Replace salary on the suspended dates with the signed indemnity.

    The established agreement day divisor is used only for this verified
    named rule, never to verify the derived ordinary absence rule. A whole
    employed month takes the whole monthly difference, including February.

    Returns:
        The priced absence, the signed-rule decision and any notices.

    Raises:
        InvalidInputError: When the rule, day quota or required salary is absent,
            or the caller contradicts a paid suspension.
    """
    work = terms.ccnl.work_rules if terms.ccnl is not None else None
    if work is None or work.criminal_suspension is None:
        msg = "the agreement has no criminal-case suspension rule"
        raise InvalidInputError(msg, field="AbsenceEvent.reason", feature="absence")
    rules = work.absence_rules
    if rules is None or rules.daily_divisor_method is not DailyDivisorMethod.BY_30:
        msg = "the agreement has no applicable daily quota for the suspension"
        raise InvalidInputError(msg, field="AbsenceEvent.reason", feature="absence")
    if (
        event.hourly_rate is not None
        or event.no_pay_due is True
        or event.suspends_accrual is True
    ):
        msg = "a named paid suspension cannot have a caller rate or no pay due"
        raise InvalidInputError(
            msg, field="AbsenceEvent.hourly_rate", feature="absence"
        )
    chain = terms.month_chain or terms.pay_chain
    if chain is None:
        msg = "the monthly salary table is required for the suspension"
        raise InvalidInputError(msg, field="AbsenceEvent.reason", feature="absence")
    rule = work.criminal_suspension
    run_chain = terms.pay_chain or chain
    normal = run_chain.base + run_chain.seniority + run_chain.allowances_total
    monthly = chain.base + chain.seniority + chain.allowances_total
    seniority = chain.seniority if rule.seniority_whole else Decimal(0)
    ria = event.ria_monthly or Decimal(0)
    due = money(chain.base * rule.table_share) + seniority + ria
    difference = max(Decimal(0), monthly - due)
    portion, count = suspension_share(event, terms.employed)
    amount = min(normal, money(difference * portion))
    settled = replace(event, hourly_rate=amount / event.hours, no_pay_due=False)
    decision = CalculationDecision(
        capability="absence",
        status=CalculationStatus.FINAL,
        reason_code="criminal_suspension_indemnity",
        rule=terms.rule_of("work_rules.criminal_suspension"),
        rule_version=terms.version,
        inputs={"table_share": rule.table_share, "days": Decimal(count)},
        amount=-amount,
    )
    issues = [
        _notice("criminal_suspension_accrual_reading", _accrual_reading(terms), work)
    ]
    if event.ria_monthly is None:
        issues.append(
            _notice(
                "criminal_suspension_ria_unstated",
                "State AbsenceEvent.ria_monthly if individual seniority pay "
                "is due; only the certain table share and known seniority "
                "are retained.",
                work,
            )
        )
    issues.append(
        _notice(
            "criminal_suspension_family",
            "Family allowance remains due if eligible; state its awarded "
            "amount as BonusEvent(kind='family_allowance') separately. "
            "A later judicial settlement is an ArrearsEvent of "
            "the amount determined by the employer.",
            work,
        )
    )
    return settled, (decision,), tuple(issues)
