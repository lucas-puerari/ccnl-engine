"""Totals of the events of a run: bases, decisions, issues and features."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.day.results import DECLARED_DAILY_QUOTA
from italian_payroll_engine.absence.month.room.rules import deduction_order
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.event.total.policies import EVENT_FEATURES
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.sickness.models import SicknessHistory
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.tfr.rules import TfrShare, tfr_notices
from italian_payroll_engine.working_time.types import OvertimeKind

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.event.handlers import EventEffect
    from italian_payroll_engine.leave.balance.models import LeaveAccount
    from italian_payroll_engine.ledger.models import PostingIntent
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.regime.room.rules import SubstituteRoom
    from italian_payroll_engine.severance.provision.models import TfrAdvancePaid
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.variable_pay.arrears.models import ApartArrears


# Hours of a part-timer beyond the contracted ones, paid whole; those an
# elastic clause only moves are already in the monthly pay.
_SUPPLEMENTARY = frozenset({
    OvertimeKind.SUPPLEMENTARY,
    OvertimeKind.SUPPLEMENTARY_NIGHT,
    OvertimeKind.ELASTIC_INCREASE,
    OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE,
})


def _paid_supplementary_hours(event: WorkEvent, result: EventEffect) -> Decimal:
    """Return hours paid by a supplementary work posting, not a bank premium.

    Returns:
        The event hours when the first item, the work pay rather than any
        shift premium, pays unbanked supplementary work; zero otherwise.
    """
    if (
        isinstance(event, OvertimeEvent)
        and event.kind in _SUPPLEMENTARY
        and not event.banked
        and result.items
        and result.items[0].amount > 0
    ):
        return event.hours
    return _ZERO


def _has_effect(effect: EventEffect) -> bool:
    """Return whether a handler posted a non-zero amount or took a decision.

    Returns:
        ``True`` when ``effect`` changes the payslip or records a decision.
    """
    decided = bool(effect.decisions or effect.apart_arrears)
    return decided or any(i.amount for i in effect.intents)


def _known_cover(effect: EventEffect) -> tuple[DayCover, ...]:
    """Return who pays the days of the event, when the effect settles it.

    Returns:
        Nothing for an event without days off, and for days no insurer pays
        in an effect that misses a fact: with the fact it may pay them.
    """
    if effect.cover is None:
        return ()
    known = not any(issue.blocks for issue in effect.issues)
    return (effect.cover,) if known or effect.cover is DayCover.INSURER else ()


@dataclass(frozen=True)
class _EventTotals:
    """Aggregated INPS/TFR/IRPEF bases, decisions and issues of the events.

    ``executed_features`` are the features of the events whose handler had an
    effect.  ``separate_irpef_base`` is the part of ``irpef_base`` withheld
    apart; ``apart_inps_base`` the part of ``inps_base`` taxed apart (art. 17
    TUIR), ``apart_arrears`` its arrears.  ``leave`` is the leave account after.
    ``paid_sick_gap`` is the deduction of the paid sick days less their pay;
    ``insurer_ratei`` and ``insurer_ferie`` the insurer's part for those pays.
    ``renewal_taxed`` are the increments taxed at 5%, ``renewal`` the decision.
    ``covers`` says who pays the days of each sickness and insured leave, but
    not that an insurer does not when the leave misses a fact;
    ``end_inps_base`` is the part of ``inps_base`` paid beside the month;
    ``tfr_advances`` the advances on the TFR the run paid;
    ``paid_supplementary_hours`` the supplementary hours paid in the run;
    ``tfr_lost`` and ``tfr_arrears`` what the absences take off ``tfr_base``
    and what the arrears add to it.
    """

    inps_base: Decimal
    tfr_base: Decimal
    irpef_base: Decimal
    fringe_value: Decimal
    fringe_inps: Decimal
    fringe_irpef: Decimal
    substitute_base: Decimal
    tfr_only_lost: Decimal = _ZERO
    work_time_cap_used: Decimal = _ZERO
    figurative_pay: Decimal = _ZERO
    separate_irpef_base: Decimal = _ZERO
    apart_inps_base: Decimal = _ZERO
    apart_arrears: tuple[ApartArrears, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()
    executed_features: frozenset[str] = frozenset()
    sickness_episodes: tuple[SicknessEpisode, ...] | None = None
    limitations: frozenset[str] = frozenset()
    leave: LeaveAccount | None = None
    paid_sick_gap: Decimal = _ZERO
    insurer_ratei: Decimal = _ZERO
    insurer_ferie: Decimal = _ZERO
    renewal_taxed: Decimal = _ZERO
    nurse_overtime_gross: Decimal = _ZERO
    nurse_overtime_taxed: Decimal = _ZERO
    renewal: CalculationDecision | None = None
    covers: tuple[DayCover, ...] = ()
    tfr_advances: tuple[TfrAdvancePaid, ...] = ()
    end_inps_base: Decimal = _ZERO
    paid_supplementary_hours: Decimal = _ZERO
    tfr_lost: Decimal = _ZERO
    tfr_arrears: Decimal = _ZERO


@dataclass
class _EventAccumulator:
    """Running totals of the events of a run, updated after each handler.

    The fringe accumulators and the work-time regime cap feed the context of
    the next event, and so do the sickness episodes recorded so far; the
    rest is summed into :class:`_EventTotals`.
    """

    cumulative_fringe: Decimal
    cumulative_taxed: Decimal
    opening_cap: RegimeCapAccount
    work_time_cap: RegimeCapAccount
    inps: Decimal = _ZERO
    tfr: Decimal = _ZERO
    tfr_only_lost: Decimal = _ZERO
    irpef: Decimal = _ZERO
    figurative_pay: Decimal = _ZERO
    separate_irpef: Decimal = _ZERO
    apart_inps: Decimal = _ZERO
    apart_arrears: tuple[ApartArrears, ...] = ()
    substitute: Decimal = _ZERO
    fringe_value: Decimal = _ZERO
    fringe_inps: Decimal = _ZERO
    fringe_irpef: Decimal = _ZERO
    items: list[PayItem] = field(default_factory=list)
    intents: list[PostingIntent] = field(default_factory=list)
    decisions: list[CalculationDecision] = field(default_factory=list)
    issues: list[CalculationIssue] = field(default_factory=list)
    executed: set[str] = field(default_factory=set)
    sickness: SicknessHistory = field(default_factory=SicknessHistory)
    sickness_changed: bool = False
    sick_units: Decimal = _ZERO
    counted_units: Decimal = _ZERO
    absences: Decimal = _ZERO
    paid_sick_gap: Decimal = _ZERO
    insurer_ratei: Decimal = _ZERO
    insurer_ferie: Decimal = _ZERO
    renewal_taxed: Decimal = _ZERO
    nurse_overtime_gross: Decimal = _ZERO
    nurse_overtime_taxed: Decimal = _ZERO
    sick_days: set[date] = field(default_factory=set)
    limitations: set[str] = field(default_factory=set)
    covers: list[DayCover] = field(default_factory=list)
    work_tfr: TfrShare = field(default_factory=TfrShare)
    paid_supplementary_hours: Decimal = _ZERO
    tfr_lost: Decimal = _ZERO
    tfr_arrears: Decimal = _ZERO

    def add(self, event: WorkEvent, result: EventEffect) -> None:
        """Add the effect of one event handler to the running totals."""
        self.paid_supplementary_hours += _paid_supplementary_hours(event, result)
        self.items.extend(result.items)
        self.intents.extend(result.intents)
        self.decisions.extend(result.decisions)
        self.issues.extend(
            issue
            for issue in result.issues
            if issue != DECLARED_DAILY_QUOTA or issue not in self.issues
        )
        feature = EVENT_FEATURES.get(type(event))
        if feature is not None and _has_effect(result):
            self.executed.add(feature)
        self.inps += result.inps_delta
        self._add_tfr(event, result)
        self.irpef += result.irpef_delta
        self.figurative_pay += result.figurative_pay
        self.separate_irpef += result.separate_irpef_delta
        self.apart_inps += result.apart_inps_delta
        self.apart_arrears += result.apart_arrears
        self.substitute += result.substitute_delta
        self.fringe_value += result.fringe_value
        self.fringe_inps += result.fringe_inps
        self.fringe_irpef += result.fringe_irpef
        self.work_time_cap = RegimeCapAccount(
            self.work_time_cap.used + result.regime_cap_used
        )
        if result.new_cumulative_fringe is not None:
            self.cumulative_fringe = result.new_cumulative_fringe
        if result.new_cumulative_taxed is not None:
            self.cumulative_taxed = result.new_cumulative_taxed
        self.limitations.update(result.limitations)
        if result.sickness_episode is not None:
            self.sickness = SicknessHistory(
                self.sickness.with_episode(result.sickness_episode)
            )
            self.sickness_changed = True
        self.sick_units += result.sick_units
        self.counted_units += result.counted_units
        if deduction_order(event) is not None:
            self.absences += result.deducted
        self.paid_sick_gap += result.paid_sick_gap
        self.insurer_ratei += result.insurer_ratei
        self.insurer_ferie += result.insurer_ferie
        self._add_substitute_pay(result)
        self.sick_days.update(result.sick_days)
        self.covers.extend(_known_cover(result))

    def _add_tfr(self, event: WorkEvent, result: EventEffect) -> None:
        """Accumulate the TFR pay, arrears and absences also on their own."""
        self.tfr += result.tfr_delta
        self.tfr_only_lost += result.tfr_only_lost
        self.work_tfr += result.work_tfr
        if isinstance(event, ArrearsEvent):
            self.tfr_arrears += result.tfr_delta
        else:
            self.tfr_lost -= min(result.tfr_delta, _ZERO)

    def _add_substitute_pay(self, result: EventEffect) -> None:
        """Accumulate the amounts assessed by uncapped substitute regimes."""
        self.renewal_taxed += result.renewal_taxed
        self.nurse_overtime_gross += result.nurse_overtime_gross
        self.nurse_overtime_taxed += result.nurse_overtime_taxed

    def room_left(self, room: SubstituteRoom | None) -> SubstituteRoom | None:
        """Return what the events so far leave of ``room`` to the next one.

        Returns:
            ``room`` less the pay already taxed apart, ``None`` for no bound.
        """
        if room is None:
            return None
        used = self.work_time_cap.used - self.opening_cap.used
        return replace(
            room,
            renewal=room.renewal - self.renewal_taxed,
            work_time=room.work_time - used,
        )

    def totals(self) -> _EventTotals:
        """Return the aggregated bases, decisions and issues of the events.

        Returns:
            The :class:`_EventTotals` of every event added so far.
        """
        return _EventTotals(
            inps_base=self.inps,
            tfr_base=self.tfr,
            tfr_only_lost=self.tfr_only_lost,
            irpef_base=self.irpef,
            figurative_pay=self.figurative_pay,
            fringe_value=self.fringe_value,
            fringe_inps=self.fringe_inps,
            fringe_irpef=self.fringe_irpef,
            substitute_base=self.substitute,
            work_time_cap_used=self.work_time_cap.used - self.opening_cap.used,
            separate_irpef_base=self.separate_irpef,
            apart_inps_base=self.apart_inps,
            apart_arrears=self.apart_arrears,
            decisions=tuple(self.decisions),
            issues=(*self.issues, *tfr_notices(self.work_tfr)),
            executed_features=frozenset(self.executed),
            sickness_episodes=(
                self.sickness.episodes if self.sickness_changed else None
            ),
            limitations=frozenset(self.limitations),
            tfr_lost=self.tfr_lost,
            tfr_arrears=self.tfr_arrears,
            paid_sick_gap=self.paid_sick_gap,
            insurer_ratei=self.insurer_ratei,
            insurer_ferie=self.insurer_ferie,
            renewal_taxed=self.renewal_taxed,
            nurse_overtime_gross=self.nurse_overtime_gross,
            nurse_overtime_taxed=self.nurse_overtime_taxed,
            covers=tuple(self.covers),
            paid_supplementary_hours=self.paid_supplementary_hours,
        )
