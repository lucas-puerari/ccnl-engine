"""Shared context and effect types for event handlers."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import CompetencePeriod, PayItem
from italian_payroll_engine.pay_item.services import _ZERO
from italian_payroll_engine.regime.eligibility.rules import RegimeFacts
from italian_payroll_engine.regime.nurse.rules import NurseOvertimeBasis
from italian_payroll_engine.sickness.term.rules import SicknessTerms
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands
from italian_payroll_engine.working_time.tfr.rules import TfrShare

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.absence.payer.models import DayCover
    from italian_payroll_engine.compensation.polling_duty.rules import PollingDutyTerms
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.event.allocation.stretch.services import StretchTerms
    from italian_payroll_engine.leave.handlers import LeaveTerms
    from italian_payroll_engine.leave.term.models import TermLeaveDates
    from italian_payroll_engine.pay_item.policies import PolicyContext, PolicyResolver
    from italian_payroll_engine.pay_item.treatment.models import EventTreatment
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.regime.models import (
        PreferentialTaxRegime,
    )
    from italian_payroll_engine.regime.room.rules import SubstituteRoom
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.insurer.rules import CalendarAdvance
    from italian_payroll_engine.termination.notice.services import NoticeTerms
    from italian_payroll_engine.variable_pay.arrears.models import ApartArrears
    from italian_payroll_engine.variable_pay.models import TravelAllowanceRules
    from italian_payroll_engine.variable_pay.reinstatement.handlers import (
        ReinstatementTerms,
    )
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.availability.handlers import (
        AvailabilityTerms,
    )
    from italian_payroll_engine.working_time.presence.handlers import PresenceTerms
    from italian_payroll_engine.working_time.standby.handlers import StandbyTerms


@dataclass(frozen=True)
class FringeThreshold:
    """Annual fringe-benefit threshold applied in a run, with its rule.

    Attributes:
        amount: Annual exemption threshold in EUR: the standard one unless
            a child is known to be in the condition of art. 12 c. 2 TUIR.
        with_children: Whether a child of the family composition is in the
            condition of art. 12 c. 2 TUIR, which selects the higher
            threshold; ``None`` when unknown.
        higher: The threshold with such a child, which an unknown
            ``with_children`` may select.
        missing_fact: The fact that leaves ``with_children`` unknown:
            ``"own_income"`` of a child, or ``None`` without a family
            composition.
        tax_year: Tax year the threshold belongs to.
        rule: Identifier of the rule the threshold comes from.
        rule_version: Version of that rule.
        source: Normative source of the threshold, when recorded.
    """

    amount: Decimal
    with_children: bool | None
    higher: Decimal
    tax_year: int
    rule: str
    rule_version: str
    source: SourceLocation | None = None
    missing_fact: str | None = None


@dataclass(frozen=True)
class _EventHandlerCtx:
    """Immutable context passed to every event handler.

    Carries all inputs that are invariant across loop iterations, plus the
    current fringe accumulators which may change after each FringeEvent and
    the work-time regime cap account, which grows after each eligible
    night, holiday or shift supplement.  ``worker_facts`` carries the
    prior-year income, the waivers, the sector and the employer activity
    every regime and the PdR read.  ``overtime_bands`` are the CCNL bands an
    overtime event without a multiplier is paid with; ``hourly`` what the
    CCNL hourly base, supplements and absence quota of a work-time event
    without the caller's value are derived from; ``sickness`` the rules
    and the episodes a sickness episode is paid with, updated after each;
    ``travel_allowance`` the exempt caps a travel allowance is assessed with;
    ``standby`` the CCNL standby rates and the worker's level;
    ``availability`` the intermittent availability rule and pay; ``presence``
    the rule of the work in a night of presence; ``leave``
    the CCNL leave rules a leave taken is decided with; ``fixed_term_leave``
    the agreed employment dates for a term-specific leave bank; ``notice`` the
    CCNL notice the indemnity of a termination is computed with;
    ``polling_duty`` what a day of electoral duty is paid on;
    ``cassa_edile_share`` the share of a bilateral fund contribution the
    INPS base takes (``CCNLParameters.cassa_edile_inps_base_share``);
    ``substitute_room`` what the taxable of the run still lets each substitute
    tax take, ``None`` for no bound;
    ``stretched`` the pay of each day of a month whose terms change;
    ``calendar_advance`` the INPS rounding carried between those dated parts.
    """

    evt_id: str
    cp: CompetencePeriod
    payment_date: date
    resolver: PolicyResolver
    context: PolicyContext
    fringe_threshold: FringeThreshold
    cumulative_fringe: Decimal
    cumulative_taxed: Decimal
    pdr_income_ceiling: Decimal | None = None
    rinnovo_regime: PreferentialTaxRegime | None = None
    work_time_regime: PreferentialTaxRegime | None = None
    work_time_cap: RegimeCapAccount = field(default_factory=RegimeCapAccount)
    worker_facts: RegimeFacts = field(default_factory=RegimeFacts)
    overtime_bands: CCNLOvertimeBands = field(default_factory=CCNLOvertimeBands)
    hourly: HourlyTerms = field(default_factory=HourlyTerms)
    sickness: SicknessTerms = field(default_factory=SicknessTerms)
    insured: InsuredTerms | None = None
    travel_allowance: TravelAllowanceRules | None = None
    standby: StandbyTerms | None = None
    availability: AvailabilityTerms | None = None
    presence: PresenceTerms | None = None
    ccnl_travel: TravelTerms | None = None
    leave: LeaveTerms | None = None
    fixed_term_leave: TermLeaveDates | None = None
    notice: NoticeTerms | None = None
    polling_duty: PollingDutyTerms | None = None
    cassa_edile_share: Decimal = _ZERO
    substitute_room: SubstituteRoom | None = None
    nurse_overtime_regime: PreferentialTaxRegime | None = None
    nurse_overtime_basis: NurseOvertimeBasis = field(default_factory=NurseOvertimeBasis)
    stretched: StretchTerms | None = None
    calendar_advance: CalendarAdvance | None = None
    backpay: ReinstatementTerms | None = None

    @property
    def tax_year(self) -> int:
        """Tax year of the run: the fringe threshold is the one of that year."""
        return self.fringe_threshold.tax_year


@dataclass
class EventEffect:
    """Accounting outputs and contribution-base deltas from one event.

    Attributes:
        items: Pay items created by the handler.
        intents: Posting intents for ledger projection (converted to entries by
            :func:`~italian_payroll_engine.ledger.posting.services.post`).
        inps_delta: Increase in the INPS contribution base.
        tfr_delta: Increase in the TFR accrual base.
        tfr_only_lost: TFR-only pay removed from that base by the absence.
        irpef_delta: Increase in the IRPEF taxable base.
        separate_irpef_delta: Part of ``irpef_delta`` withheld apart from
            the pay of the period, as a premium (art. 23 c. 2 lett. b) DPR
            600/1973).
        substitute_delta: Increase in the PdR substitute-tax base.
        apart_inps_delta: Part of ``inps_delta`` taxed apart (art. 17 TUIR):
            its employee contributions reduce that taxable, not the
            ordinary one (art. 19 c. 2).
        apart_arrears: Arrears taxed apart, whose tax waits for those
            contributions.
        fringe_value: Total fringe benefit value (FringeEvent only).
        fringe_inps: Fringe INPS-taxable portion (FringeEvent only).
        fringe_irpef: Fringe IRPEF-taxable portion (FringeEvent only).
        new_cumulative_fringe: Updated cumulative fringe YTD (FringeEvent only).
        new_cumulative_taxed: Updated cumulative taxed fringe (FringeEvent only).
        regime_cap_used: Part of the annual cap of the work-time regime
            consumed by the event.
        renewal_taxed: Renewal increment of the event taxed at 5%.
        decisions: Decisions taken on the event, e.g. a regime eligibility.
        issues: Conditions raised by the event; each blocks payability.
        sickness_episode: Sickness episode the event processed, cut at its
            last processed day, to record in the accrual state.
        sick_units: Units of the monthly pay the sickness episode deducted
            within the comporto.
        counted_units: All the units it deducted, those past it included.
        sick_days: Sick days within the comporto the episode paid.
        paid_sick_gap: Deduction of the sick days the CCNL pays less what is
            paid for them (``EpisodePay.paid_gap``).
        insurer_ratei: Part of an insurer indemnity for the ratei of the
            extra months, which the CCNL withholds when it pays them.
        insurer_ferie: Part of an INAIL indemnity for the ferie, which the CCNL
            withholds as they are taken.
        limitations: Ids of the engine limitations whose path it took.
        figurative_pay: Pay a public employee loses in a leave, on which the
            credit and life insurance contributions are due all the same.
        work_tfr: Place in the TFR base of the overtime or premium it pays.
        cover: Who pays the days a sickness or an insured leave takes off the
            month; ``None`` when the handler could not say it.
    """

    items: list[PayItem] = field(default_factory=list)
    intents: list[PostingIntent] = field(default_factory=list)
    inps_delta: Decimal = _ZERO
    tfr_delta: Decimal = _ZERO
    tfr_only_lost: Decimal = _ZERO
    irpef_delta: Decimal = _ZERO
    figurative_pay: Decimal = _ZERO
    separate_irpef_delta: Decimal = _ZERO
    substitute_delta: Decimal = _ZERO
    apart_inps_delta: Decimal = _ZERO
    apart_arrears: tuple[ApartArrears, ...] = ()
    fringe_value: Decimal = _ZERO
    fringe_inps: Decimal = _ZERO
    fringe_irpef: Decimal = _ZERO
    new_cumulative_fringe: Decimal | None = None
    new_cumulative_taxed: Decimal | None = None
    regime_cap_used: Decimal = _ZERO
    renewal_taxed: Decimal = _ZERO
    nurse_overtime_gross: Decimal = _ZERO
    nurse_overtime_taxed: Decimal = _ZERO
    decisions: list[CalculationDecision] = field(default_factory=list)
    issues: list[CalculationIssue] = field(default_factory=list)
    sickness_episode: SicknessEpisode | None = None
    sick_units: Decimal = _ZERO
    counted_units: Decimal = _ZERO
    sick_days: frozenset[date] = frozenset()
    paid_sick_gap: Decimal = _ZERO
    insurer_ratei: Decimal = _ZERO
    insurer_ferie: Decimal = _ZERO
    limitations: tuple[str, ...] = ()
    work_tfr: TfrShare = field(default_factory=TfrShare)
    cover: DayCover | None = None

    @property
    def deducted(self) -> Decimal:
        """What the event takes off the pay of the run."""
        account = AccountKind.EMPLOYEE_DEDUCTIONS
        return sum((i.amount for i in self.intents if i.account is account), _ZERO)


def _treatment_deltas(
    treatment: EventTreatment, gross: Decimal
) -> tuple[Decimal, Decimal, Decimal]:
    """Return (inps_delta, tfr_delta, irpef_delta) for a standard event.

    Returns:
        A triple of gross or zero for each axis per the treatment policy.
    """
    return (
        gross if treatment.inps else _ZERO,
        gross if treatment.tfr else _ZERO,
        gross if treatment.irpef else _ZERO,
    )
