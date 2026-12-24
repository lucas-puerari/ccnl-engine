"""Daily CCNL integration targets of a work injury."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.probation.rules import (
    fixed_term_left_out,
    law_alone,
    probation_rules,
)
from ccnl_engine.absence.insured.waiting.rules import on_injury_base
from ccnl_engine.calendar.holiday.loaders import load_national_holidays
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus, IssueCause
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.sickness.holiday.rules import legacy_section_issue

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.models import InjuryRates, InjuryRules
    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.absence.insured.services import InsuredTerms
    from ccnl_engine.sickness.holiday.models import SicknessHoliday

_ZERO = Decimal(0)
#: Capability of a work injury.
_INJURY = "workplace_injury"
#: The CCNL leaves the top-up of a day of the injury open.
TOP_UP_OPEN = "injury_top_up_open"
#: The CCNL pays the injury by category and the category is not stated.
CATEGORY_UNKNOWN = "injury_category_unknown"


def worker_rules(
    clause: InjuryRules, terms: InsuredTerms, injury_on: date
) -> InjuryRules:
    """Return the injury rules of the worker of ``terms``.

    Returns:
        :meth:`InjuryRules.for_worker` of the apprenticeship and of the
        seniority on the injury day, ``None`` when not known, less what the
        CCNL keeps from a fixed-term worker or one in the probation.
    """
    seniority = terms.seniority
    months = None if seniority is None else seniority.months_at(injury_on)
    rules = clause.for_worker(apprentice=terms.apprentice, seniority_months=months)
    if fixed_term_left_out(rules, terms):
        return law_alone(rules)
    return on_injury_base(probation_rules(rules, terms, injury_on), terms.pay)


def netted_apart(rules: InjuryRules, rates: InjuryRates) -> tuple[InjuryRules, ...]:
    """Return the bands of ``rules`` whose top-ups are netted apart.

    A half, two thirds or three quarters of the pay that include the INAIL
    indemnity are not above the 75% INAIL pays from the 91st day.  No CCNL text
    settles whether the difference is by band or by month: by the general
    criterion, what INAIL pays above them is not set against the top-up of the
    full-pay days of the same month.  The month as a whole would give none.

    Returns:
        ``rules`` alone, or the bands above the highest INAIL rate and the
        others, each with the other ones at ``0``.
    """
    highest = max(b.rate for b in rates.bands)
    bands = rules.integration_bands
    if not rules.inail_indemnity or not any(_ZERO < b.rate <= highest for b in bands):
        return (rules,)
    return tuple(
        rules.model_copy(
            update={
                "integration_bands": tuple(
                    b
                    if (b.rate <= highest) is below
                    else b.model_copy(update={"rate": _ZERO})
                    for b in bands
                )
            }
        )
        for below in (False, True)
    )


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
        start = max(first, band.starts_on(injury_on))
        end = (
            last
            if after is None
            else min(last, after.starts_on(injury_on) - timedelta(days=1))
        )
        target += band.rate * pay.owed(start, end)
    return target


def tops_up(rules: InjuryRules, injury_on: date, day: date) -> bool:
    """Return whether the top-up runs on ``day``.

    Returns:
        ``False`` on a day of the band at ``0`` that ends the top-up, whose
        INAIL indemnity is then not set against the top-up of the days
        before (Commercio art. 193: none after the 180th day); ``True``
        otherwise.
    """
    held = [b for b in rules.integration_bands if b.starts_on(injury_on) <= day]
    return not held or held[-1].rate > 0


def part_integration(
    rules: InjuryRules,
    pay: MonthPay,
    injury_on: date,
    span: tuple[date, date],
    indemnified_pay: Decimal,
    shares: dict[date, Decimal],
    holidays: frozenset[date],
) -> tuple[Decimal, frozenset[date]]:
    """Return the top-up of the indemnified days, each holiday by itself.

    The days of ``span`` are compared as a whole with what INAIL pays for
    them (``shares``).  A holiday the CCNL pays as a day of its own is taken
    out and compared alone: what INAIL pays for a Sunday is not set against it.

    Returns:
        The employer's top-up, rounded to cents, and the days it tops up.
    """
    target = integration_target(rules, pay, injury_on, *span, indemnified_pay)
    if target is None:
        return _ZERO, frozenset()
    covered = {d: s for d, s in shares.items() if tops_up(rules, injury_on, d)}
    alone: dict[date, Decimal] = {}
    for day in holidays if rules.holiday is not None else ():
        if not span[0] <= day <= span[1]:
            continue
        quota = pay.owed(day, day)
        reached = integration_target(rules, pay, injury_on, day, day, quota) or _ZERO
        share = pay.grossed(covered.pop(day, _ZERO), net_basis=rules.net_basis)
        target -= reached
        if reached > share:
            alone[day] = reached - share
    insurer = money(sum(covered.values(), _ZERO))
    rest = money(max(target - pay.grossed(insurer, net_basis=rules.net_basis), _ZERO))
    days = frozenset(covered) if rest else frozenset[date]()
    return money(rest + sum(alone.values(), _ZERO)), days | alone.keys()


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
            base = daily if rules.average_pay else quota
            ordinary = integration_target(rules, pay, injury_on, day, day, base)
            integration = (
                _ZERO
                if ordinary is None
                else max(
                    ordinary - pay.grossed(insurer, net_basis=rules.net_basis), _ZERO
                )
            )
            already = insurer + integration
        extra += max(target.rate * quota - already, _ZERO)
    return money(extra)


def _open_points(
    rules: InjuryRules | None, injury_on: date, last: date
) -> list[CalculationIssue]:
    """Return what the CCNL leaves open on a day of the injury up to ``last``.

    Returns:
        One provisional issue for each band with an ``open_point`` that
        starts by ``last``.
    """
    return [
        CalculationIssue(
            code=TOP_UP_OPEN,
            message=band.open_point,
            status=CalculationStatus.PROVISIONAL,
            capability=_INJURY,
            cause=IssueCause.RULE,
        )
        for band in (() if rules is None else rules.integration_bands)
        if band.open_point is not None and band.starts_on(injury_on) <= last
    ]


def injury_issues(
    rules: InjuryRules | None,
    terms: InsuredTerms,
    span: tuple[date, date],
    injury_on: date,
) -> list[CalculationIssue]:
    """Return what the pay of the injury leaves open, by its clause or a fact.

    Returns:
        The missing-fact issue of a covered holiday in the span
        (:func:`legacy_section_issue`), and one when the CCNL pays the injury
        of the legacy section apart and the employer does not state its
        section: the run pays the other section, the CCNL's text in force;
        the category not stated of a CCNL that pays the categories apart, and
        the open points of the bands (:func:`_open_points`).
    """
    issues = _open_points(rules, injury_on, span[1])
    if terms.injury_by_category and terms.category is None:
        issues.append(
            CalculationIssue(
                code=CATEGORY_UNKNOWN,
                message="The CCNL pays a work injury by the category of the worker; "
                "state Employment.category, the general rule is paid meanwhile.",
                status=CalculationStatus.INCOMPLETE,
                fact="category",
                capability=_INJURY,
            )
        )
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
