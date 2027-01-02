"""Amounts of a sickness episode in a run: deduction, indemnity, top-up.

Sick-day units use the CCNL quota; rounded monthly deductions are capped.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from itertools import accumulate, pairwise
from typing import TYPE_CHECKING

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
from italian_payroll_engine.sickness.day.recognition.rules import recognised_share
from italian_payroll_engine.sickness.day.rules import (
    SickDayKind,
    SickDaySegment,
    classify_days,
)
from italian_payroll_engine.sickness.day.unit.rules import (
    ordinary_segment_pay,
    segment_units,
)
from italian_payroll_engine.sickness.pay.agreed.rules import treatment_pay
from italian_payroll_engine.sickness.pay.daily_share.rules import with_daily_share
from italian_payroll_engine.sickness.pay.hourly.rules import hourly_segment_pay
from italian_payroll_engine.sickness.pay.insurer.rules import (
    ratei_of,
    rounding_of,
)
from italian_payroll_engine.sickness.pay.month.rules import (
    month_quota,
    segment_adjustments,
    within_month,
)
from italian_payroll_engine.sickness.pay.reduced.rules import reduced_exclusion
from italian_payroll_engine.sickness.pay.reference.historical.rules import (
    comparator_amount,
    historical_gross,
)
from italian_payroll_engine.sickness.pay.segment.rules import (
    _PAID_KINDS,
    _segment_pay,
    _without_accessory,
)
from italian_payroll_engine.sickness.pay.site_allowance.rules import site_allowance_pay
from italian_payroll_engine.sickness.pay.therapy.rules import (
    alternate_basis_days,
    therapy_target,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.insurer.rules import CalendarAdvance
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["EpisodePay", "episode_pay"]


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
    therapy = terms.therapy_monthly_pay
    therapy_days = alternate_basis_days(therapy, episode)
    segments = classify_days(
        episode, span, terms.history, rules, alternate_basis_days=therapy_days
    )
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
    historical = historical_gross(episode, terms)
    parts = zip(segments, units, bases, ordinary, adjustments, strict=True)
    for segment, unit, usual, base, deduction_adjustment in parts:
        fraction = unit / quota.divisor
        target, adjustment = therapy_target(
            therapy,
            therapy_days,
            segment.first,
            fraction,
            (comparator_amount(base, historical, fraction), deduction_adjustment),
        )
        paid = _segment_pay(
            segment,
            target,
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
            adjustment=adjustment
            - reduced_exclusion(
                segment,
                recognised.ccnl.full_pay_integration_rate,
                terms.reduced_monthly_exclusion,
                fraction,
            ),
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
