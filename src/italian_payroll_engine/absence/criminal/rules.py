"""Price a named precautionary suspension without changing ordinary absence gates."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.unit.rules import DAILY_DIVISORS
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.criminal.models import CriminalSuspensionRule
    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.extra_month.reduced_pay.models import ReducedPayRule
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

REASON = "criminal_case_suspension"


def named(event: AbsenceEvent, terms: HourlyTerms) -> bool:
    """Whether the event asks for an agreement's criminal suspension clause.

    Returns:
        Whether a named rule is present for the absence.
    """
    return (
        event.reason == REASON
        and applicable_rule(terms.ccnl, terms.level_code) is not None
    )


def applicable_rule(
    ccnl: CCNL | None, level_code: str | None
) -> CriminalSuspensionRule | None:
    """Select the signed suspension rule for the worker.

    Returns:
        The rule, or None when absent or restricted to other levels.
    """
    work = None if ccnl is None else ccnl.work_rules
    rule = None if work is None else work.criminal_suspension
    if rule is not None and rule.level_codes and level_code not in rule.level_codes:
        return None
    return rule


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


def named_suspension_quota(
    event: AbsenceEvent, terms: HourlyTerms
) -> tuple[Decimal, int]:
    """Use the same portion for current salary and fixed allowance accruals.

    Returns:
        The fraction of a monthly quota removed and the calendar days covered.

    Raises:
        InvalidInputError: When the divisor or partial-month working days are missing.
    """
    work = present(present(terms.ccnl).work_rules)
    rule = present(work.criminal_suspension)
    method = (
        None if work.absence_rules is None else work.absence_rules.daily_divisor_method
    )
    if not rule.use_working_day_quota and method is DailyDivisorMethod.BY_30:
        return suspension_share(event, terms.employed)
    divisor = DAILY_DIVISORS.get(method) if method is not None else None
    if not rule.use_working_day_quota or divisor is None:
        msg = "the agreement has no applicable daily quota for the suspension"
        raise InvalidInputError(msg, field="AbsenceEvent.reason", feature="absence")
    _, count = suspension_share(event, terms.employed)
    if not count:
        return Decimal(0), 0
    day = present(terms.employed)[0]
    if count == monthrange(day.year, day.month)[1]:
        return Decimal(1), count
    if event.working_days is None or count != len(event.days):
        msg = "state the suspension's working days within each employed month"
        raise InvalidInputError(
            msg, field="AbsenceEvent.working_days", feature="absence"
        )
    return min(Decimal(1), event.working_days / divisor), count


def _accrual_reading(clause: ReducedPayRule | None) -> str:
    """Describe the thirteenth rateo at the agreement's stated share.

    Returns:
        The nonblocking reading of the suspended employment period.
    """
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


def _table_elements(
    rule: CriminalSuspensionRule, chain: MonthlyPayChain, level_code: str | None
) -> Decimal:
    """Sum the elements of the worker the clause counts in the table pay.

    Returns:
        Their monthly amount, zero without a clause for the level.
    """
    named_elements = rule.table_elements
    if named_elements is None or (
        named_elements.level_codes and level_code not in named_elements.level_codes
    ):
        return Decimal(0)
    return sum(
        (v for a, v in chain.allowances if a.code in named_elements.codes), Decimal(0)
    )


def _retained_table(
    rule: CriminalSuspensionRule, chain: MonthlyPayChain, level_code: str | None
) -> Decimal:
    """Price tabellare separately from the caller's RIA.

    Returns:
        The retained table pay, including any retained scale steps.
    """
    table = chain.base + _table_elements(rule, chain, level_code)
    if rule.table_includes_seniority:
        return money((table + chain.seniority) * rule.table_share)
    seniority = chain.seniority if rule.seniority_whole else Decimal(0)
    return money(table * rule.table_share) + seniority


def lost_outside_tfr(event: AbsenceEvent, terms: HourlyTerms) -> Decimal:
    """Return the suspended allowances that were never in the TFR base.

    The indemnity replaces them, whole or for the share of an element it counts.

    Returns:
        Their amount for the suspended part of the month.
    """
    chain = present(terms.month_chain or terms.pay_chain)
    rule = present(applicable_rule(terms.ccnl, terms.level_code))
    outside = replace(
        chain, allowances=tuple(x for x in chain.allowances if not x[0].tfr_relevant)
    )
    kept = _table_elements(rule, outside, terms.level_code) * rule.table_share
    portion, _ = named_suspension_quota(event, terms)
    return money((outside.allowances_total - kept) * portion)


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
    rule = applicable_rule(terms.ccnl, terms.level_code)
    if rule is None:
        msg = "the agreement has no criminal-case suspension rule"
        raise InvalidInputError(msg, field="AbsenceEvent.reason", feature="absence")
    portion, count = named_suspension_quota(event, terms)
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
    work = present(present(terms.ccnl).work_rules)
    run_chain = terms.pay_chain or chain
    normal = run_chain.base + run_chain.seniority + run_chain.allowances_total
    monthly = chain.base + chain.seniority + chain.allowances_total
    ria = event.ria_monthly or Decimal(0)
    due = _retained_table(rule, chain, terms.level_code) + ria
    difference = max(Decimal(0), monthly - due)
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
    clause = present(terms.ccnl).parameters.thirteenth_reduced_pay
    issues = [
        _notice("criminal_suspension_accrual_reading", _accrual_reading(clause), work)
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
