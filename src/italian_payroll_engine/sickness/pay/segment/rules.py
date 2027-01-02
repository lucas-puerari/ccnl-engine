"""Calculate the insurer and employer shares of a sickness segment."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.part_time.week.rules import limited_top_up
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.sickness.day.episode_extension.rules import short_band_gross
from italian_payroll_engine.sickness.day.rules import (
    SickDayKind,
    SickDaySegment,
    _accessory_exempt,
)
from italian_payroll_engine.sickness.hospital.rules import before_reduction
from italian_payroll_engine.sickness.owed.rules import is_accessory
from italian_payroll_engine.sickness.pay.insurer.rules import (
    inps_share,
)
from italian_payroll_engine.sickness.pay.reduced.rules import reduced_integration
from italian_payroll_engine.sickness.pay.share.rules import share_integration

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.reference.minimum.rules import (
        NetPayReference,
    )
    from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

_PAID_KINDS = frozenset({SickDayKind.CARENZA, SickDayKind.INDEMNIFIED})


def _grossed(
    share: Decimal,
    rules: SickPayRules,
    terms: SicknessTerms,
    counted: Decimal = Decimal(1),
    *,
    reference: NetPayReference | None = None,
    target_delta: Decimal = _ZERO,
) -> Decimal:
    """Return the INPS share as gross pay, for a CCNL of the net daily pay.

    The INPS indemnity bears no contributions, the company integration does:
    on the net basis the share is divided by one less the worker's INPS rate.
    ``counted`` is the part of it the CCNL sets against the integration.

    Returns:
        The counted share on the gross basis, grossed up on the net one.
    """
    share *= counted
    if not rules.ccnl.net_basis:
        return money(share)
    if reference is not None and share > _ZERO:
        return reference.grossed(share, terms.employee_rate, target_delta)
    return money(share / (1 - terms.employee_rate))


def _segment_pay(
    segment: SickDaySegment,
    base: Decimal,
    rules: tuple[SickPayRules, SicknessTerms],
    *,
    excluded: bool,
    inps_base: Decimal | None = None,
    treatment: Decimal = _ZERO,
    counted: Decimal = Decimal(1),
    insurer_quota: Decimal | None = None,
    adjustment: Decimal = _ZERO,
    rounding: Decimal = _ZERO,
    reference: NetPayReference | None = None,
) -> tuple[Decimal, Decimal, Decimal]:
    """Return the INPS advance, integration and carenza pay of one segment.

    Past the fixed-term limit nothing is paid; past the comporto only INPS
    pays. Direct INPS payments are not advanced. Employer shares add to INPS.
    ``treatment`` is the CCNL pay of the days with an agreed diaria
    (:func:`~italian_payroll_engine.sickness.pay.agreed.rules.treatment_pay`): the
    worker
    receives no less.  ``counted`` is the part of the INPS share the CCNL
    sets against the integration.

    Returns:
        ``(inps, integration, carenza)`` of the segment.
    """
    if segment.kind is SickDayKind.FIXED_TERM_LIMIT:
        return _ZERO, _ZERO, _ZERO
    insurer_quota = base if insurer_quota is None else insurer_quota
    share = inps_share(segment, insurer_quota, inps_base, rules[1])
    advanced = (
        share + rounding
        if segment.kind is not SickDayKind.CARENZA and not segment.inps_direct
        else _ZERO
    )
    if excluded or segment.kind is SickDayKind.BEYOND_COMPORTO:
        return advanced, _ZERO, _ZERO
    rules = _inpatient_basis(rules, segment)
    # The integration is measured before a reduction it does not make up.
    offset = _ZERO if segment.lost else rounding
    segment = before_reduction(segment)
    share = inps_share(segment, insurer_quota, inps_base, rules[1]) + offset
    own = segment.ccnl_rate
    rate = segment.worker_rate if own is None else own
    equivalent = base != insurer_quota
    base = max(_ZERO, base + adjustment)
    worker = money(max(base * rate, treatment))
    if segment.kind is SickDayKind.CARENZA:
        return advanced, _ZERO, worker
    gross = _gross_target(segment, rules[0])
    own = share_integration(segment, rules[0], base, share)
    if own is not None:
        return advanced, own, _ZERO
    insurer = (
        share
        if gross
        else _grossed(
            share,
            *rules,
            counted,
            reference=reference,
            target_delta=worker - base,
        )
    )
    reduced = reduced_integration(segment, rules[0].ccnl, base, insurer)
    if reduced is not None:
        return advanced, reduced, _ZERO
    integration = max(_ZERO, worker - insurer)
    if equivalent:
        factor = _factor(rules, gross=gross)
        offset = share if gross else share * counted / factor
        integration = limited_top_up(integration, worker, offset, factor)
    return advanced, integration, _ZERO


def _inpatient_basis(
    rules: tuple[SickPayRules, SicknessTerms], segment: SickDaySegment
) -> tuple[SickPayRules, SicknessTerms]:
    """Use the net wage rules only on an inpatient segment that selects them.

    Returns:
        The segment's pricing rules and the unchanged run terms.
    """
    if not segment.inpatient_net:
        return rules
    pay, terms = rules
    net = pay.ccnl.model_copy(update={"net_basis": True})
    return replace(pay, ccnl=net), terms


def _gross_target(segment: SickDaySegment, rules: SickPayRules) -> bool:
    """Check whether a holiday or short-illness band changes the pay basis.

    Returns:
        Whether the target uses gross instead of the CCNL's usual basis.
    """
    holiday = rules.ccnl.holiday
    return (
        holiday is not None and holiday.gross_basis and segment.first in rules.holidays
    ) or any(
        short_band_gross(
            band.gross_basis,
            band.holds(segment.first_index),
            rules.ccnl.full_from_first_day_over is not None,
            segment.worker_rate,
        )
        for band in rules.ccnl.day_bands
    )


def _factor(rules: tuple[SickPayRules, SicknessTerms], *, gross: bool) -> Decimal:
    """Find the contribution factor for the top-up's pay basis.

    Returns:
        One for a gross target or the share left after employee contributions.
    """
    if rules[0].ccnl.net_basis and not gross:
        return 1 - rules[1].employee_rate
    return Decimal(1)


def _short_accessory(
    segment: SickDaySegment,
    episode: SicknessEpisode,
    rules: SickPayRules,
    quota: DailyQuota,
    chain: MonthlyPayChain,
    unit: Decimal,
) -> Decimal:
    """Restore the fixed accessory of a short illness after the statutory cut.

    Returns:
        The accessory pay owed after the first ten days, or zero.
    """
    short = rules.ccnl.owed
    if (
        short is None
        or short.short_illness_accessory_workdays is None
        or segment.first_index <= (rules.ccnl.first_days_without_accessory_pay or 0)
        or segment.kind not in _PAID_KINDS
    ):
        return _ZERO
    # Without a stated schedule, use the five-day working week, favouring the
    # worker where the text counts working rather than calendar days.
    workdays = sum(
        (episode.started_on.toordinal() - 1 + offset) % 7 < 5
        for offset in range((episode.ended_on - episode.started_on).days + 1)
    )
    if workdays >= short.short_illness_accessory_workdays:
        return _ZERO
    monthly = sum(
        (
            value
            for allowance, value in chain.allowances
            if allowance.code in short.short_illness_accessory_codes
        ),
        _ZERO,
    )
    rate = segment.ccnl_rate
    share = segment.worker_rate if rate is None else rate
    share /= rules.pay_share or Decimal(1)
    return money(monthly * unit * share / quota.divisor)


def _restored_accessory(
    paid: tuple[Decimal, Decimal, Decimal],
    segment: SickDaySegment,
    episode: SicknessEpisode,
    rules: SickPayRules,
    quota: DailyQuota,
    chain: MonthlyPayChain,
    unit: Decimal,
) -> tuple[Decimal, Decimal, Decimal] | None:
    """Restore accessory pay for protected days or eligible short illnesses.

    Returns:
        Restored payment, or ``None`` if no accessory is due.
    """
    protected = _accessory_exempt(episode, segment.first, rules.ccnl)
    if protected and segment.kind in _PAID_KINDS:
        excluded = rules.ccnl.owed.excluded if rules.ccnl.owed else ()
        restored = money(
            sum(
                (
                    value
                    for allowance, value in chain.allowances
                    if allowance.code in excluded
                    and is_accessory(allowance, rules.ccnl)
                ),
                _ZERO,
            )
            * unit
            / quota.divisor
        )
    else:
        restored = _short_accessory(segment, episode, rules, quota, chain, unit)
        if not restored:
            return None
    if segment.kind is SickDayKind.CARENZA:
        return paid[0], paid[1], paid[2] + restored
    return paid[0], paid[1] + restored, paid[2]


def _without_accessory(
    paid: tuple[Decimal, Decimal, Decimal],
    segment: SickDaySegment,
    episode: SicknessEpisode,
    rules: SickPayRules,
    quota: DailyQuota,
    chain: MonthlyPayChain,
    unit: Decimal,
) -> tuple[Decimal, Decimal, Decimal]:
    """Remove accessory pay from the first days of an unprotected illness.

    Returns:
        The INPS, integration and waiting-period amounts after the cut.
    """
    limit = rules.ccnl.first_days_without_accessory_pay
    excluded_codes = rules.ccnl.owed.excluded if rules.ccnl.owed else ()
    restored = _restored_accessory(paid, segment, episode, rules, quota, chain, unit)
    if restored is not None:
        return restored
    if limit is None or segment.first_index > limit or segment.kind not in _PAID_KINDS:
        return paid
    monthly = sum(
        (
            value
            for allowance, value in chain.allowances
            if allowance.code not in excluded_codes
            and is_accessory(allowance, rules.ccnl)
        ),
        _ZERO,
    )
    rate = segment.ccnl_rate
    share = segment.worker_rate if rate is None else rate
    cut = min(money(monthly * unit * share / quota.divisor), paid[1] + paid[2])
    from_waiting = min(cut, paid[2])
    return paid[0], paid[1] - (cut - from_waiting), paid[2] - from_waiting
