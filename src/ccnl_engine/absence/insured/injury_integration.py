"""Daily CCNL integration targets of a work injury."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.calendar.holiday.loaders import load_national_holidays
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.sickness.base.normal.rules import normal_share
from ccnl_engine.sickness.holiday.rules import legacy_section_issue

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.models import InjuryRates, InjuryRules
    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.absence.insured.services import InsuredTerms
    from ccnl_engine.sickness.holiday.models import SicknessHoliday

_ZERO = Decimal(0)
#: Capability of a work injury.
_INJURY = "workplace_injury"


def worker_rules(
    clause: InjuryRules, terms: InsuredTerms, injury_on: date
) -> InjuryRules:
    """Return the injury rules of the worker of ``terms``.

    Returns:
        :meth:`InjuryRules.for_worker` of the apprenticeship and of the
        seniority on the injury day, ``None`` when not known.
    """
    seniority = terms.seniority
    months = None if seniority is None else seniority.months_at(injury_on)
    return clause.for_worker(apprentice=terms.apprentice, seniority_months=months)


def integration_target(
    rules: InjuryRules,
    pay: MonthPay,
    injury_on: date,
    first: date,
    last: date,
    indemnified_pay: Decimal,
) -> Decimal | None:
    """Return the pay the top-up reaches on the indemnified days.

    Returns:
        ``integration_rate`` of their pay, else the rate of each band on
        the pay of its days; ``None`` without a top-up.
    """
    if rules.integration_rate is not None:
        return rules.integration_rate * indemnified_pay
    if not rules.integration_bands:
        return None
    target = _ZERO
    bands = rules.integration_bands
    for band, after in zip(bands, (*bands[1:], None), strict=True):
        start = max(first, injury_on + timedelta(days=band.day_from))
        end = (
            last
            if after is None
            else min(last, injury_on + timedelta(days=after.day_from - 1))
        )
        target += band.rate * pay.owed(start, end)
    return target


def injury_offset(insurer: Decimal, rules: InjuryRules, pay: MonthPay) -> Decimal:
    """Return the INAIL share as set against the top-up.

    The INAIL indemnity is computed on the monthly pay, without the ratei of
    the extra months: only the elements outside the normal pay leave it.

    Returns:
        The share the CCNL counts, grossed up on a net basis.
    """
    counted = normal_share(pay.chain) if rules.normal_pay_indemnity else Decimal(1)
    return pay.grossed(insurer * counted, net_basis=rules.net_basis)


def tops_up(rules: InjuryRules, injury_on: date, day: date) -> bool:
    """Return whether the top-up runs on ``day``.

    Returns:
        ``False`` on a day of the band at ``0`` that ends the top-up, whose
        INAIL indemnity is then not set against the top-up of the days
        before (Commercio art. 193: none after the 180th day); ``True``
        otherwise.
    """
    offset = (day - injury_on).days
    held = [b for b in rules.integration_bands if b.day_from <= offset]
    return not held or held[-1].rate > 0


def holiday_extra(
    rules: InjuryRules,
    rates: InjuryRates,
    pay: MonthPay,
    injury_on: date,
    first: date,
    last: date,
    waiting_end: date,
    daily: Decimal,
    holidays: frozenset[date],
    target: SicknessHoliday,
) -> Decimal:
    """Top each covered holiday up after the pay already due on that day.

    The injury day remains paid in full. On waiting days the employer pays
    the carenza; on later days INAIL and the ordinary CCNL integration count
    toward the target. Compute daily before summing, then round once.

    Returns:
        The employer's additional holiday integration, rounded to cents.
    """
    extra = _ZERO
    for day in sorted(holidays):
        if not first <= day <= last or day == injury_on:
            continue
        quota = pay.owed(day, day)
        if day <= waiting_end:
            rate = max(rules.carenza_rate or rates.carenza_rate, rates.carenza_rate)
            already = rate * quota
        else:
            insurer = rates.rate_on((day - injury_on).days) * daily
            ordinary = integration_target(rules, pay, injury_on, day, day, quota)
            integration = (
                _ZERO
                if ordinary is None
                else max(ordinary - injury_offset(insurer, rules, pay), _ZERO)
            )
            already = insurer + integration
        extra += max(target.rate * quota - already, _ZERO)
    return money(extra)


def section_issues(
    rules: InjuryRules | None, terms: InsuredTerms, span: tuple[date, date]
) -> list[CalculationIssue]:
    """Return the issues of an unstated legacy section of the employer.

    Returns:
        The missing-fact issue of a covered holiday in the span
        (:func:`legacy_section_issue`), and one when the CCNL pays the injury
        of the legacy section apart and the employer does not state its
        section: the run pays the other section, the CCNL's text in force.
    """
    issues = []
    holiday = legacy_section_issue(
        None if rules is None else rules.holiday,
        load_national_holidays(),
        *span,
        terms.employer,
        _INJURY,
    )
    if holiday is not None:
        issues.append(holiday)
    split = terms.rules is not None and terms.rules.legacy_section_injury is not None
    stated = terms.employer is not None and (
        terms.employer.legacy_section_applicable is not None
    )
    if split and not stated:
        issues.append(
            CalculationIssue(
                code="missing_fact",
                message="The CCNL pays a work injury by the section of the employer "
                "(EmployerProfile.legacy_section_applicable), which is not stated: "
                "the run pays the section in force, not the legacy one.",
                status=CalculationStatus.INCOMPLETE,
                fact="legacy_section_applicable",
                capability=_INJURY,
            )
        )
    return issues
