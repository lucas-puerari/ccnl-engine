"""Handler of a sickness episode: deduction, INPS indemnity and CCNL top-up.

The run that posts the monthly pay of a month pays the sick days of the episode in
that month and in the employment. Each day is classified by
:func:`~italian_payroll_engine.sickness.day.rules.classify_days`; the payable days of
each class
are counted with the CCNL daily quota of an unpaid absence, so a hire, a termination,
an absence and a sick day count the same days. For each class the run deducts the
daily pay and pays back:

- the INPS indemnity (``sickness_inps_item``), outside the contribution base;
- the employer integration up to the CCNL target, and the waiting-period
  pay, as ``sickness_item``.

Every episode records one ``sickness`` decision.  A missing CCNL rule posts
nothing and raises an incomplete issue; a worker the bundle cannot place
inside or outside INPS cover is paid as uncovered with a provisional issue.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.weekly.rules import quota_week_issues
from italian_payroll_engine.compensation.hourly.absence.handlers import post_absence
from italian_payroll_engine.compensation.hourly.absence.rules import span_days
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
    _treatment_deltas,
)
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import (
    AbsenceDeduction,
    PayItem,
    SicknessInpsItem,
    SicknessItem,
)
from italian_payroll_engine.pay_item.services import (
    _ZERO,
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.sickness.carenza_adjustment.rules import carenza_adjustment
from italian_payroll_engine.sickness.day.condition.rules import in_probation
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.holiday.category.rules import (
    holiday_category_issue,
)
from italian_payroll_engine.sickness.holiday.rules import legacy_section_issue
from italian_payroll_engine.sickness.issue.handlers import (
    episode_decision,
    episode_issues,
    episode_window_notices,
)
from italian_payroll_engine.sickness.notice.rules import episode_terms
from italian_payroll_engine.sickness.owed.rules import kept_share
from italian_payroll_engine.sickness.pay.agreed.rules import waiting_global_issues
from italian_payroll_engine.sickness.pay.guarantee.rules import within_wage_guarantee
from italian_payroll_engine.sickness.pay.handlers import EpisodePay, episode_pay
from italian_payroll_engine.sickness.pay.reference.historical.rules import (
    historical_pay_issues,
)
from italian_payroll_engine.sickness.pay.site_allowance.hospital.rules import (
    hospital_daily_allowance,
)
from italian_payroll_engine.sickness.pay.tuberculosis.rules import (
    tuberculosis_allowance,
)
from italian_payroll_engine.sickness.short.rules import (
    short_notice,
    with_short_deduction,
)
from italian_payroll_engine.sickness.variant.rules import section_issue
from italian_payroll_engine.variable_pay.reflection.policies import suspension_tfr

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = [
    "EpisodePay",
    "_handle_sickness_episode",
    "episode_pay",
]


def _item(
    item_id: str, amount: Decimal, units: Decimal, inps: bool, ctx: _EventHandlerCtx
) -> tuple[PayItem, AccountKind, str]:
    """Return the pay item of one episode amount, its account and kind.

    Returns:
        An absence deduction for a negative amount, an INPS indemnity item
        when ``inps``, a sickness item otherwise.
    """
    cp, day = ctx.cp, ctx.payment_date
    if amount < _ZERO:
        deduction = AbsenceDeduction(
            item_id=item_id,
            competence_period=cp,
            payment_date=day,
            quantity=units,
            amount=-amount,
            absence_days=units,
        )
        return deduction, AccountKind.EMPLOYEE_DEDUCTIONS, "absence_deduction"
    if inps:
        indemnity = SicknessInpsItem(
            item_id=item_id,
            competence_period=cp,
            payment_date=day,
            quantity=Decimal(1),
            amount=amount,
            sick_days=units,
        )
        return indemnity, AccountKind.CASH_EARNINGS, "sickness_inps_item"
    paid = SicknessItem(
        item_id=item_id,
        competence_period=cp,
        payment_date=day,
        quantity=Decimal(1),
        amount=amount,
        sick_days=units,
    )
    return paid, AccountKind.CASH_EARNINGS, "sickness_item"


def _postings(
    pay: EpisodePay, ctx: _EventHandlerCtx, allowance: Decimal = _ZERO
) -> tuple[list[PayItem], list[PostingIntent], tuple[Decimal, Decimal, Decimal]]:
    """Return the items, intents and base deltas of the episode amounts.

    Returns:
        ``(items, intents, (inps, tfr, irpef))``.
    """
    evt = ctx.evt_id
    sickness = _require_resolution(ctx.resolver, "sickness_item", ctx.context)
    indemnity = _require_resolution(ctx.resolver, "sickness_inps_item", ctx.context)
    indemnified = pay.units_of(SickDayKind.INDEMNIFIED)
    carenza = pay.units_of(SickDayKind.CARENZA)
    lines = (
        (f"{evt}_abs", -pay.absence, sickness, indemnified + carenza),
        (f"{evt}_inps", pay.inps, indemnity, indemnified),
        (f"{evt}_intg", pay.integration, sickness, indemnified),
        (f"{evt}_crnz", pay.carenza, sickness, carenza),
        (f"{evt}_daily_allowance", allowance, sickness, _ZERO),
    )
    items: list[PayItem] = []
    intents: list[PostingIntent] = []
    away = sum((pay.units_of(kind) for kind in SickDayKind), _ZERO)
    deltas = [_ZERO, suspension_tfr(ctx.insured, away, pay.sick_days), _ZERO]
    for item_id, amount, resolution, units in lines:
        if amount == _ZERO:
            continue
        item, account, kind = _item(
            item_id, amount, units, resolution is indemnity, ctx
        )
        items.append(item)
        prefix = "deduction" if amount < _ZERO else "cash"
        intents.append(
            PostingIntent(
                entry_id=f"{prefix}_{item_id}",
                source_item_id=item_id,
                pay_item_kind=kind,
                account=account,
                amount=abs(amount),
                policy_decision_id=resolution.policy_id,
            )
        )
        treatment = _treatment_from_resolution(resolution)
        for axis, delta in enumerate(_treatment_deltas(treatment, amount)):
            deltas[axis] += delta
    return items, intents, (deltas[0], deltas[1], deltas[2])


_UNPAID = frozenset({SickDayKind.BEYOND_COMPORTO, SickDayKind.FIXED_TERM_LIMIT})


def _absence_days(pay: EpisodePay) -> tuple[tuple[date, int], ...]:
    """Return the sick days within the comporto with their episode index.

    Returns:
        The days of every segment but those past the comporto or the
        fixed-term limit.
    """
    return tuple(
        day
        for segment in pay.segments
        if segment.kind not in _UNPAID
        for day in span_days(
            segment.first, segment.last, segment.first, segment.first_index
        )
    )


def _span(episode: SicknessEpisode, terms: SicknessTerms) -> tuple[date, date]:
    """Return the sick days of ``episode`` the run pays.

    Returns:
        The days of the episode within the employed days of the month.

    Raises:
        InvalidInputError: When the run posts no monthly pay, or the
            episode does not touch the employed days of its month, or when
            the episode is an imported hourly appointment.
    """
    if episode.medical_visit_hours is not None:
        msg = "Use MedicalVisitEvent for an hourly appointment in the current run"
        raise InvalidInputError(msg, field="SicknessEpisode.medical_visit_hours")
    employed = terms.employed
    span = None if employed is None else episode.within(*employed)
    if span is None:
        msg = (
            f"sickness episode '{episode.episode_id}' must be passed to the run "
            "that posts the monthly pay of a month it touches, within the "
            "employment"
        )
        raise InvalidInputError(msg, field="SicknessEpisode", feature="sickness")
    return span


def _post_percentages(
    effect: EventEffect,
    event: SicknessEpisode,
    terms: SicknessTerms,
    days: tuple[tuple[date, int], ...],
    ctx: _EventHandlerCtx,
) -> None:
    """Add the percentages the CCNL owes on the sick ``days`` to the effect."""
    rules = terms.rules
    owed = None if rules is None else rules.ccnl.owed
    kept = {day: kept_share(event, owed, index, day) for day, index in days}
    length = terms.history.offset(event) + event.days
    absence = None if ctx.insured is None else ctx.insured.absence
    if absence is not None and rules is not None:
        on_trial = frozenset(day for day, _ in days if in_probation(rules, day))
        absence = replace(absence, on_trial=on_trial)
    post_absence(effect, absence, "sickness", days, length, ctx, kept)


def _handle_sickness_episode(
    event: SicknessEpisode, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the sick days of ``event`` in the month of the run.

    Returns:
        The items, entries, base deltas, decision and issues, and the episode
        cut at its last day in the month, to record, but a cycle of thermal cures.
    """
    terms = episode_terms(ctx.sickness, event)
    span = _span(event, terms)
    room_pay = None if ctx.insured is None else ctx.insured.pay
    paid = with_short_deduction(
        episode_pay(
            event, span, terms, room_pay=room_pay, advance=ctx.calendar_advance
        ),
        event,
        span,
        terms,
    )
    pay = within_wage_guarantee(paid, event, terms)
    issues = episode_issues(event, pay, terms)
    notice = short_notice(terms.short_unstated, event)
    issues = issues if notice is None else (*issues, notice)
    rules = terms.rules
    if rules is not None and terms.holidays is not None:
        missing = legacy_section_issue(
            rules.ccnl.holiday,
            terms.holidays,
            *span,
            None if ctx.insured is None else ctx.insured.employer,
            "sickness",
        )
        if missing is not None:
            issues = (*issues, missing)
        elif terms.section_unstated:
            issues = (*issues, section_issue())
    asked = holiday_category_issue(
        "sickness", terms.category_holidays, () if pay is None else pay.segments
    )
    if asked is not None:
        issues = (*issues, asked)
    effect = EventEffect(
        decisions=[episode_decision(event, span, pay, terms, issues)],
        issues=[
            *issues,
            *quota_week_issues(terms.quota, "sickness"),
            *episode_window_notices(event, pay, terms),
            *historical_pay_issues(event, terms),
            *waiting_global_issues(event, terms, pay),
        ],
        sickness_episode=None if event.thermal_cure else event.through(span[1]),
    )
    if pay is None:
        return effect
    effect.items, effect.intents, deltas = _postings(
        pay,
        ctx,
        hospital_daily_allowance(event, pay, terms)
        + tuberculosis_allowance(event, pay, terms),
    )
    adjustment = carenza_adjustment(event, terms)
    if adjustment is not None:
        amount, units, decision = adjustment
        item_id = f"{ctx.evt_id}_crnz_extension"
        item, account, kind = _item(item_id, amount, units, False, ctx)
        resolution = _require_resolution(ctx.resolver, "sickness_item", ctx.context)
        effect.items.append(item)
        effect.intents.append(
            PostingIntent(
                entry_id=f"cash_{item_id}",
                source_item_id=item_id,
                pay_item_kind=kind,
                account=account,
                amount=amount,
                policy_decision_id=resolution.policy_id,
            )
        )
        extra = _treatment_deltas(_treatment_from_resolution(resolution), amount)
        deltas = (deltas[0] + extra[0], deltas[1] + extra[1], deltas[2] + extra[2])
        effect.decisions.append(decision)
    effect.sick_units = pay.units_of(SickDayKind.INDEMNIFIED) + pay.units_of(
        SickDayKind.CARENZA
    )
    effect.counted_units = sum(pay.units, _ZERO)
    effect.sick_days = pay.sick_days
    effect.paid_sick_gap = pay.paid_gap
    effect.insurer_ratei, effect.cover = pay.insurer_ratei, pay.cover
    effect.inps_delta, effect.tfr_delta, effect.irpef_delta = deltas
    _post_percentages(effect, event, terms, _absence_days(pay), ctx)
    return effect
