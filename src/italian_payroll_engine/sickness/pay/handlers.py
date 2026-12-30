"""Amounts of a sickness episode in a run: deduction, indemnity, top-up.

Sick-day units use the CCNL quota; rounded monthly deductions are capped.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.part_time.week.rules import limited_top_up
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.sickness.base.normal.rules import (
    episode_share,
    insurer_ratei,
)
from italian_payroll_engine.sickness.base.rules import episode_daily_base
from italian_payroll_engine.sickness.cumulation.results import (
    CumulationReport,
    cumulation_report,
)
from italian_payroll_engine.sickness.day.episode_extension import short_band_gross
from italian_payroll_engine.sickness.day.recognition import recognised_share
from italian_payroll_engine.sickness.day.rules import (
    SickDayKind,
    SickDaySegment,
    _accessory_exempt,
    classify_days,
)
from italian_payroll_engine.sickness.day.unit.rules import (
    ordinary_segment_pay,
    segment_units,
)
from italian_payroll_engine.sickness.hospital.rules import before_reduction
from italian_payroll_engine.sickness.pay.agreed.rules import treatment_pay
from italian_payroll_engine.sickness.pay.daily_share import with_daily_share
from italian_payroll_engine.sickness.pay.hourly import hourly_segment_pay
from italian_payroll_engine.sickness.pay.insurer.rules import (
    inps_share,
    ratei_of,
    rounding_of,
)
from italian_payroll_engine.sickness.pay.month.rules import (
    month_quota,
    segment_adjustments,
    within_month,
)
from italian_payroll_engine.sickness.pay.reduced import reduced_integration
from italian_payroll_engine.sickness.pay.share.rules import share_integration
from italian_payroll_engine.sickness.pay.site_allowance.rules import site_allowance_pay

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.insurer.rules import CalendarAdvance
    from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

__all__ = ["EpisodePay", "episode_pay"]

_PAID_KINDS = frozenset({SickDayKind.CARENZA, SickDayKind.INDEMNIFIED})


@dataclass(frozen=True)
class EpisodePay:
    """Amounts of one episode in the run.

    Attributes:
        segments: The classified sick days of the run.
        units: Payable units of each segment.
        absence: Daily pay of the sick days, deducted.
        inps: INPS indemnity.
        integration: Employer integration on indemnified days.
        carenza: Employer pay of the waiting period.
        report: What a CCNL treatment counted over several episodes rests
            on; ``None`` for a per-episode CCNL.
        inps_base: INPS daily base the INPS share is computed on, on
            calendar days; ``None`` when the share falls back to the CCNL
            daily quota.
        insurer_ratei: Part of the INPS indemnity for the ratei of the extra
            months, which the CCNL withholds when it pays them.
        unpaid: Units of the days nobody pays.
    """

    segments: tuple[SickDaySegment, ...]
    units: tuple[Decimal, ...]
    absence: Decimal = _ZERO
    inps: Decimal = _ZERO
    integration: Decimal = _ZERO
    carenza: Decimal = _ZERO
    report: CumulationReport | None = None
    inps_base: Decimal | None = None
    insurer_ratei: Decimal = _ZERO
    unpaid: Decimal = _ZERO

    @property
    def cover(self) -> DayCover:
        """Who pays the days, INPS also when it pays the worker directly."""
        if any(s.inps_rate > 0 for s in self.segments):
            return DayCover.INSURER
        return DayCover.NOBODY if self.unpaid else DayCover.EMPLOYER

    @property
    def paid(self) -> Decimal:
        """Everything paid back to the worker for the sick days."""
        return self.inps + self.integration + self.carenza

    @property
    def paid_gap(self) -> Decimal:
        """The deduction of sick days the CCNL pays less what is paid for them.

        A month whose sick days the payslip pays (Previambiente art. 65 c. 8)
        is a month paid in full: this amount puts the run back at its pay.

        Returns:
            ``absence - paid`` when every sick day of the run is a waiting
            or an indemnified day within the comporto; zero otherwise.
        """
        within = all(s.kind in _PAID_KINDS for s in self.segments)
        return self.absence - self.paid if self.segments and within else _ZERO

    @property
    def sick_days(self) -> frozenset[date]:
        """Days of the segments, within the comporto and past it."""
        return frozenset(
            s.first + timedelta(days=step)
            for s in self.segments
            for step in range((s.last - s.first).days + 1)
        )

    def units_of(self, kind: SickDayKind) -> Decimal:
        """Return the payable units of the segments of ``kind``.

        Returns:
            Their sum, zero without such a segment.
        """
        # One unit count per segment: the ``strict`` of the ``zip`` never
        # matters.
        pairs = zip(self.segments, self.units, strict=True)  # pragma: no mutate
        return sum((u for s, u in pairs if s.kind is kind), _ZERO)


def _grossed(
    share: Decimal,
    rules: SickPayRules,
    terms: SicknessTerms,
    counted: Decimal = Decimal(1),
) -> Decimal:
    """Return the INPS share as gross pay, for a CCNL of the net daily pay.

    The INPS indemnity bears no contributions, the company integration does:
    on the net basis the share is divided by one less the worker's INPS rate.
    ``counted`` is the part of it the CCNL sets against the integration.

    Returns:
        The counted share on the gross basis, grossed up on the net one.
    """
    if not rules.ccnl.net_basis:
        return money(share * counted)
    return money(share * counted / (1 - terms.employee_rate))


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
    insurer = share if gross else _grossed(share, *rules, counted)
    reduced = reduced_integration(segment, rules[0].ccnl, base, insurer)
    if reduced is not None:
        return advanced, reduced, _ZERO
    integration = max(_ZERO, worker - insurer)
    if equivalent:
        factor = _factor(rules, gross=gross)
        offset = share if gross else share * counted / factor
        integration = limited_top_up(integration, worker, offset, factor)
    return advanced, integration, _ZERO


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
    protected = _accessory_exempt(episode, segment.first)
    if episode.service_cause is True and not rules.ccnl.service_cause_full_pay:
        protected = (
            episode.serious_illness is True
            or segment.first in (episode.excluded_comporto_days or ())
            or any(
                first <= segment.first <= last
                for first, last in episode.hospital_stays or ()
            )
        )
    if protected and segment.kind in _PAID_KINDS:
        excluded = rules.ccnl.owed.excluded if rules.ccnl.owed else ()
        restored = money(
            sum(
                (
                    value
                    for allowance, value in chain.allowances
                    if allowance.accessory_pay and allowance.code in excluded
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
            if allowance.accessory_pay and allowance.code not in excluded_codes
        ),
        _ZERO,
    )
    rate = segment.ccnl_rate
    share = segment.worker_rate if rate is None else rate
    cut = min(money(monthly * unit * share / quota.divisor), paid[1] + paid[2])
    from_waiting = min(cut, paid[2])
    return paid[0], paid[1] - (cut - from_waiting), paid[2] - from_waiting


def episode_pay(
    episode: SicknessEpisode,
    span: tuple[date, date],
    terms: SicknessTerms,
    *,
    room_pay: MonthPay | None = None,
    advance: CalendarAdvance | None = None,
) -> EpisodePay | None:
    """Return the amounts of ``episode`` over ``span``.

    The deduction of each segment is the pay of the units of the month
    counted up to its end, earlier episodes of the run included, less the
    pay of those counted before it: the month is rounded once, so the sick
    days of a month never deduct more than its pay.  A worker paid by the
    hour is not paid the sick hours, so nothing is deducted for them.

    Returns:
        The amounts, ``None`` when the CCNL lacks the sickness rule or the
        daily quota.
    """
    rules, quota, chain = terms.rules, terms.quota, terms.chain
    if rules is None or quota is None or chain is None:
        return None
    recognised = recognised_share(rules, episode)
    segments = classify_days(episode, span, terms.history, rules)
    excluded = rules.ccnl.apprentices_excluded and terms.apprentice
    units = within_month(
        segment_units(segments, quota, unpaid=excluded),
        terms.counted,
        quota.divisor,
    )
    inps = integration = carenza = ratei = unpaid = _ZERO
    inps_base = episode_daily_base(episode, terms)
    counted_part = episode_share(
        episode, terms, chain, inps_base, rules.ccnl.counted_indemnity
    )
    ratei_part = insurer_ratei(episode, terms, chain, inps_base)
    reached = (
        month_quota(chain, counted, quota.divisor)
        for counted in accumulate(units, initial=terms.counted)
    )
    bases = tuple(after - before for before, after in pairwise(reached))
    hourly_spec = (
        rules.ccnl.hourly_employer_integration if terms.paid_by_the_hour else None
    )
    ordinary = tuple(
        ordinary_segment_pay(segment, quota, chain, usual, unpaid=excluded)
        for segment, usual in zip(segments, bases, strict=True)
    )
    adjustments = segment_adjustments(ordinary, room_pay)
    absence = (
        _ZERO
        if terms.paid_by_the_hour
        else sum(ordinary, _ZERO) + sum(adjustments, _ZERO)
    )
    parts = zip(segments, units, bases, ordinary, adjustments, strict=True)
    for segment, unit, usual, base, adjustment in parts:
        paid = _segment_pay(
            segment,
            base,
            (recognised, terms),
            excluded=excluded or not (unit or base or adjustment),
            inps_base=inps_base,
            treatment=treatment_pay(
                segment, episode, rules, terms, base, unit / quota.divisor
            )
            if unit
            else _ZERO,
            counted=counted_part,
            insurer_quota=usual,
            adjustment=adjustment,
            rounding=rounding_of(
                advance, episode.episode_id, segment, inps_base, terms, unit
            ),
        )
        paid = hourly_segment_pay(
            paid,
            hourly_spec,
            segment,
            episode,
            terms,
            chain,
            quota.divisor,
            excluded=excluded,
        )
        paid = with_daily_share(paid, segment, episode, terms, excluded=excluded)
        paid = _without_accessory(paid, segment, episode, rules, quota, chain, unit)
        paid = site_allowance_pay(paid, segment, chain, rules.ccnl, quota.divisor)
        unpaid += unit if paid == (_ZERO, _ZERO, _ZERO) else _ZERO
        ratei += ratei_of(segment, inps_base, terms, paid[1], ratei_part)
        inps, integration, carenza = (
            inps + paid[0],
            integration + paid[1],
            carenza + paid[2],
        )
    cumulative = rules.cumulative(episode, terms.history)
    report = None if cumulative is None else cumulation_report(cumulative, span)
    return EpisodePay(
        segments,
        units,
        absence,
        inps,
        integration,
        carenza,
        report,
        inps_base,
        money(ratei),
        unpaid,
    )
