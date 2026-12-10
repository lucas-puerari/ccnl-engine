"""Amounts of a sickness episode in a run: deduction, indemnity, top-up.

The payable units of each class of sick days are counted with the CCNL
daily quota.  The sick days of a month, earlier episodes of the run
included, never count more than one monthly pay, and their pay is rounded
once on the units counted so far, so the deductions of the month add up to
at most its pay.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.pay_item.services import _ZERO
from ccnl_engine.sickness.base.rules import (
    episode_daily_base,
    indemnified_days,
    weekdays_only,
)
from ccnl_engine.sickness.cumulation.results import (
    CumulationReport,
    cumulation_report,
)
from ccnl_engine.sickness.day.rules import (
    SickDayKind,
    SickDaySegment,
    classify_days,
    segment_units,
)
from ccnl_engine.sickness.pay.daily_share import with_daily_share
from ccnl_engine.sickness.pay.hourly import hourly_segment_pay
from ccnl_engine.sickness.pay.reduced import reduced_integration

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.sickness.day.models import SickPayRules
    from ccnl_engine.sickness.models import SicknessEpisode
    from ccnl_engine.sickness.term.rules import (
        SicknessTerms,
    )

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
    """

    segments: tuple[SickDaySegment, ...]
    units: tuple[Decimal, ...]
    absence: Decimal = _ZERO
    inps: Decimal = _ZERO
    integration: Decimal = _ZERO
    carenza: Decimal = _ZERO
    report: CumulationReport | None = None
    inps_base: Decimal | None = None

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


def _quota(chain: MonthlyPayChain, units: Decimal, divisor: Decimal) -> Decimal:
    """Return the pay of ``units`` of the ``divisor`` units of ``chain``.

    Returns:
        The prorated base, seniority and allowances, each rounded once.
    """
    part = chain.prorated(units, divisor)
    return part.base + part.seniority + part.absence_total


def _within_month(
    units: tuple[Decimal, ...], counted: Decimal, divisor: Decimal
) -> tuple[Decimal, ...]:
    """Clip the deducted units so the month never counts more than ``divisor``.

    Episodes of the same month are counted from their own first day, so
    their units can add up to more than a monthly pay (27 working days of a
    ``by_26`` month).  The units past what is left of the month after the
    ``counted`` units of earlier episodes are dropped.

    Returns:
        One unit count per segment, in segment order.
    """
    left = divisor - counted
    clipped: list[Decimal] = []
    for unit in units:
        kept = min(unit, left)
        left -= kept
        clipped.append(kept)
    return tuple(clipped)


def _grossed(share: Decimal, rules: SickPayRules, terms: SicknessTerms) -> Decimal:
    """Return the INPS share as gross pay, for a CCNL of the net daily pay.

    The INPS indemnity bears no contributions, the company integration does:
    on the net basis the share is divided by one less the worker's INPS rate.

    Returns:
        ``share`` on the gross basis, grossed up on the net one.
    """
    if not rules.ccnl.net_basis:
        return share
    return money(share / (1 - terms.employee_rate))


def _inps_share(
    segment: SickDaySegment,
    base: Decimal,
    inps_base: Decimal | None,
    terms: SicknessTerms,
) -> Decimal:
    """Return the INPS share of the days of one segment.

    Returns:
        The INPS daily base times the days of the segment INPS pays, when
        known; else the CCNL pay of its units; times the INPS rate.
    """
    if inps_base is None:
        return money(base * segment.inps_rate)
    first, last = segment.first, segment.last
    holidays = (
        frozenset() if terms.holidays is None else terms.holidays.between(first, last)
    )
    days = indemnified_days(first, last, holidays, weekdays=weekdays_only(terms))
    return money(inps_base * days * segment.inps_rate)


def _segment_pay(
    segment: SickDaySegment,
    base: Decimal,
    rules: tuple[SickPayRules, SicknessTerms],
    *,
    excluded: bool,
    inps_base: Decimal | None = None,
) -> tuple[Decimal, Decimal, Decimal]:
    """Return the INPS advance, integration and carenza pay of one segment.

    A day past the fixed-term limit (D.L. 463/1983 art. 5) is unpaid; a day
    past the comporto has the INPS share alone (art. 2110 c.c.); an INPS
    share paid by INPS directly is not advanced.  An ``employer_share`` is
    paid on the pay, whatever INPS pays.

    Returns:
        ``(inps, integration, carenza)`` of the segment.
    """
    if segment.kind is SickDayKind.FIXED_TERM_LIMIT:
        return _ZERO, _ZERO, _ZERO
    share = _inps_share(segment, base, inps_base, rules[1])
    advanced = (
        share
        if segment.kind is not SickDayKind.CARENZA and not segment.inps_direct
        else _ZERO
    )
    if excluded or segment.kind is SickDayKind.BEYOND_COMPORTO:
        return advanced, _ZERO, _ZERO
    worker = money(base * segment.worker_rate)
    if segment.kind is SickDayKind.CARENZA:
        return advanced, _ZERO, worker
    holiday = rules[0].ccnl.holiday
    gross = (
        holiday is not None
        and holiday.gross_basis
        and segment.first in rules[0].holidays
    ) or any(
        band.gross_basis and band.holds(segment.first_index)
        for band in rules[0].ccnl.day_bands
    )
    if rules[0].ccnl.employer_share is not None:
        # A share of the pay of its own (Pubblici esercizi art. 250 c. 3):
        # it makes up no INPS shortfall.
        return advanced, money(base * segment.employer_rate), _ZERO
    insurer = share if gross else _grossed(share, *rules)
    reduced = reduced_integration(segment, rules[0].ccnl, base, insurer)
    integration = max(_ZERO, worker - insurer) if reduced is None else reduced
    return advanced, integration, _ZERO


def episode_pay(
    episode: SicknessEpisode, span: tuple[date, date], terms: SicknessTerms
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
    segments = classify_days(episode, span, terms.history, rules)
    units = _within_month(
        segment_units(segments, quota.method, quota.divisor, quota.daily_hours),
        terms.counted,
        quota.divisor,
    )
    absence = inps = integration = carenza = _ZERO
    excluded = rules.ccnl.apprentices_excluded and terms.apprentice
    inps_base = episode_daily_base(episode, terms)
    counted = terms.counted
    before = _quota(chain, counted, quota.divisor)
    hourly_spec = (
        rules.ccnl.hourly_employer_integration if terms.paid_by_the_hour else None
    )
    for segment, unit in zip(segments, units, strict=True):  # pragma: no mutate
        paid = (_ZERO, _ZERO, _ZERO)
        if unit != _ZERO:
            counted += unit
            reached = _quota(chain, counted, quota.divisor)
            base, before = reached - before, reached
            absence += _ZERO if terms.paid_by_the_hour else base
            paid = _segment_pay(
                segment, base, (rules, terms), excluded=excluded, inps_base=inps_base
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
        inps, integration, carenza = (
            inps + paid[0],
            integration + paid[1],
            carenza + paid[2],
        )
    cumulative = rules.cumulative(episode, terms.history)
    report = None if cumulative is None else cumulation_report(cumulative, span)
    return EpisodePay(
        segments, units, absence, inps, integration, carenza, report, inps_base
    )
