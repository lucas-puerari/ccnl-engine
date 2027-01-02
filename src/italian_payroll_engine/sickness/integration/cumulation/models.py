"""Sick pay and comporto counted over the sickness of several episodes."""

from __future__ import annotations

import itertools
from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.comporto.chain.models import ChainComporto
from italian_payroll_engine.sickness.comporto.disability.models import (
    DisabilityExtension,
)
from italian_payroll_engine.sickness.comporto.leave.models import LeavePastComporto
from italian_payroll_engine.sickness.comporto.models import HospitalComportoRule
from italian_payroll_engine.sickness.comporto.prolonged.models import ProlongedComporto
from italian_payroll_engine.sickness.cumulation.calendar_pay.models import (
    CalendarFullPay,
)
from italian_payroll_engine.sickness.cumulation.dependants.models import (
    DependantsRate,
)
from italian_payroll_engine.sickness.cumulation.doubling.models import (
    ShortAbsenceDoubling,
)
from italian_payroll_engine.sickness.cumulation.exclusions.rules import CountExclusions
from italian_payroll_engine.sickness.cumulation.extended.relapse.rules import (
    HospitalRelapseProtection,
)
from italian_payroll_engine.sickness.cumulation.pay_count.rules import PayCountRules
from italian_payroll_engine.sickness.cumulation.vertical.models import VerticalLimits
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
    SicknessTermBand,
)
from italian_payroll_engine.sickness.integration.condition.models import (
    HospitalStayRule,
    SeriousIllnessRule,
    ShortAbsenceReduction,
)
from italian_payroll_engine.sickness.integration.contract.models import (
    ContractShareComporto,
)
from italian_payroll_engine.sickness.integration.contract.paid.models import (
    PaidPeriodProportion,
)
from italian_payroll_engine.sickness.integration.contract.rounded.models import (
    RoundedTermPay,
)
from italian_payroll_engine.sickness.integration.proportion.models import (
    ContractProportion,
)

__all__ = ["SicknessCumulation"]


class SicknessCumulation(BaseModel):
    """Sick pay and comporto counted over the sickness of several episodes.

    The treatment chain sums the sick days of consecutive episodes until one
    starts at least :attr:`reset_after_days` calendar days after the return
    to work; the comporto sums the sick days within the
    :attr:`window_years` that end on the day considered.  Without
    ``reset_after_days`` the full-pay days are counted over the same window
    as the comporto (CCNL lavoro domestico Art. 27 c. 7: "per un massimo di
    8, 10, 15 giorni complessivi nell'anno").

    Attributes:
        window_years: Years of sickness the comporto is counted over.
        episode_window_provenance: Clause anchoring the lookback to the start
            of the current episode. Otherwise the window moves with the day.
        share_with_injury: Count sickness and work injury together for pay.
        reset_after_days: Calendar days of work after which a new episode
            starts a new treatment chain; ``None`` counts the full-pay days
            over the window.
        reduced_integration_rate: Rate of the days of the chain past the
            full-pay days of the band.
        reduced_monthly_exclusion: Full-time monthly amount included in
            conglobated pay but excluded from the reduced sickness target
            for indefinite-term staff, not from ordinary pay or INPS.
        dependants_rate: The higher reduced rate of a worker with several
            dependants, if any.
        bands: Seniority bands, in increasing seniority; the first starts
            at ``0`` months.
        short_absences: Reduction of repeated short absences of the year, if any.
        hospital_stay: Hospital stays paid in full within the reduced days,
            if the CCNL says so.
        serious_illness: Treatment of a particularly serious illness, if
            the CCNL has one.
        hospital_comporto: Hospital stays left out of the comporto, if the
            CCNL says so.
        no_hospital_clause: The articles read, when no clause is on hospital
            stays: such a day is as any other (Comunicazione art. 69).
        hospital_excluded_from_counts: Whether hospital days are excluded
            from both the rolling sick-pay count and the comporto count.
        convalescence_max_days: Days of the certified continuous
            convalescence after a hospital stay
            (``SicknessEpisode.convalescence``) left out of both counts with
            the stays, from the first day of each convalescence (Assaeroporti
            G34 point 6: 120); ``None`` leaves none out.
        disability_increase: Share by which the full-pay and comporto
            limits grow for an episode of an attested disability
            (``SeriousIllnessKind.ATTESTED_DISABILITY``; Assaeroporti G34
            point 10: 0.30), the days rounded up; ``None`` for none.
        excluded_from_counts: The other absences both counts leave out, if
            the CCNL says so (Esercizi cinematografici art. 64).
        fixed_term_comporto_days: Comporto of a fixed-term worker, when the
            CCNL caps it below the band's (Alimentari art. 47: 4 months).
        fixed_term_comporto_share: The same cap as a part of the planned
            length of the contract (Autoscuole art. 41 c. 14).
        fixed_term_proportion: The full pay and the comporto of a short
            fixed-term contract, in proportion to its planned length.
        fixed_term_whole: Source of a clause that wants the treatment in
            proportion to the contract and prints no scale (Logistica art. 55
            c. 15): it is paid whole while the contract lasts.
        hospital_restart_day: Day of a hospital stay from which the
            treatment starts anew (Concia art. 60 C: "Il trattamento
            economico suindicato ricomincia ex novo [...] dal 16° giorno di
            ricovero ospedaliero"); ``None`` when the CCNL has no such rule.
        restart_after_full_pay_months: Months after the end of the full
            pay from which a new episode starts the treatment anew (Concia
            art. 60 C: "assenza per malattia iniziata dopo dodici mesi dal
            giorno in cui è cessato il diritto al trattamento economico del
            100%"); ``None`` without such a rule.
        qualifying_kinds: Documented conditions eligible for extended limits;
            when empty, the general serious-illness flag decides as before.
        periodic_checks_outside_comporto: Whether the episodes of periodic
            checks (``SicknessEpisode.periodic_check``) are left out of the
            comporto (Concia art. 60 B).
        prolonged: The comporto prolungato some sickness histories reach
            in place of the band's comporto, if the CCNL has one.
        chain_limits: What a comporto over the chain adds (ANIA artt. 44
            and 46), if anything.
        working_days: Whether the counts are of working days, not of
            calendar days (Unionchimica art. 45: "giorni 215 lavorativi");
            the window stays of calendar days.
        pay_count: The days a pay count over the window (no
            ``reset_after_days``) leaves out or counts twice, if any.
        short_doubled: The short absences both counts add once more, if the
            CCNL says so (Unimatica-Confapi art. 70).
        vertical: The limits of a vertical part time, counted in the days it
            agreed to work, if the CCNL has its own (Unimatica-Confapi art. 27).
        disability: The comporto a certified disability extends, if any.
        term_bands: The bands of a fixed-term or apprenticeship contract by
            its planned length (Chimica art. 40 B-C), in place of the
            seniority bands for a contract the shortest of them holds.
        disabled_comporto_increase: Share by which the comporto grows for a
            worker with a certified disability (the role
            ``certified_disability``; Chimica art. 31 B, renewal of 2025:
            "estesi di un ulteriore 30%"), the days rounded up; the pay is
            not extended.  ``None`` for none.
        therapy_cap_share: The therapy days (``excluded_treatment_days``)
            left out of the comporto at most, as a share of the comporto
            (Chimica art. 31 B: "fino ad un massimo di un periodo pari al
            100% del periodo di comporto spettante"); ``None`` for no cap.
        therapy_unpaid: Whether the days the therapy days add to the
            comporto keep the job but not the pay (Ceramica art. 37: the
            50% periods "sono prolungati di un ulteriore numero di giornate
            pari a quelle di ricovero ospedaliero", not of the therapy days).
        exhausted_restart_stay_days: A hospital stay longer than these days,
            in the episode that exhausted the treatment, starts it anew
            from its first day (Chimica art. 31 C, renewal of 2025:
            "ricomincia ex novo in caso di ricovero ospedaliero superiore a
            10 giorni"); ``None`` for no such rule.
        reduced_uncovered_only: Whether a day past the full-pay days is paid
            only when INPS pays nothing for it (Radiotelevisive art. 51: "non
            può sommarsi all'indennità INPS e pertanto opererà esclusivamente
            per i periodi [...] non coperti dall'intervento economico
            dell'INPS"); ``False`` tops the INPS share up to the rate.
        continuous_extension_event_days: Days the illness in course at the end
            of the comporto must pass for ``continuous_extension_days``,
            whatever the earlier ones (Mobilità Area AF art. 31.6: "Qualora
            l'ultimo evento morboso in atto al termine del periodo di comporto
            risulti di durata superiore a 40 giorni"); ``None`` asks that the
            illness reach the comporto alone, in a permanent contract.
        extra_months_within_comporto: Whether the extra months accrue only
            for the sick days within the comporto (Lavoro domestico art. 39
            c. 3: "nei limiti del periodo di conservazione del posto";
            Commercio, protocol of the operatori di vendita, art. 17).
        leave_past_comporto: The leave that stops on the sick days past the
            comporto, if any (Unimatica art. 68).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    window_years: int = Field(ge=1)
    episode_window_provenance: RuleProvenance | None = None
    share_with_injury: bool = False
    reset_after_days: int | None = Field(default=None, ge=1)
    reduced_integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    dependants_rate: DependantsRate | None = None
    reduced_monthly_exclusion: Decimal = Field(default=Decimal(0), ge=0)
    bands: tuple[SicknessSeniorityBand, ...] = Field(min_length=1)
    short_absences: ShortAbsenceReduction | None = None
    hospital_stay: HospitalStayRule | None = None
    serious_illness: SeriousIllnessRule | None = None
    hospital_comporto: HospitalComportoRule | None = None
    no_hospital_clause: RuleProvenance | None = None
    hospital_excluded_from_counts: bool = False
    convalescence_max_days: int | None = Field(default=None, ge=1)
    disability_increase: Decimal | None = Field(default=None, gt=0, le=1)
    excluded_from_counts: CountExclusions | None = None
    fixed_term_proportion: ContractProportion | None = None
    fixed_term_paid_period: PaidPeriodProportion | None = None
    fixed_term_rounded_pay: RoundedTermPay | None = None
    fixed_term_whole: RuleProvenance | None = None
    fixed_term_protection_provenance: RuleProvenance | None = None
    calendar_full_pay: CalendarFullPay | None = None
    hospital_restart_day: int | None = Field(default=None, ge=1)
    restart_after_well_months: int | None = Field(default=None, ge=1)
    restart_provenance: RuleProvenance | None = None
    continuous_extension_days: int = Field(default=0, ge=0)
    hospital_relapse: HospitalRelapseProtection | None = None
    continuous_extension_gap_months: int = Field(default=0, ge=0)
    continuous_extension_event_days: int | None = Field(default=None, ge=1)
    certified_extension_days: int = Field(default=0, ge=0)
    extension_provenance: RuleProvenance | None = None
    fixed_term_comporto_days: int | None = Field(default=None, ge=1)
    fixed_term_comporto_share: ContractShareComporto | None = None
    restart_after_full_pay_months: int | None = Field(default=None, ge=1)
    periodic_checks_outside_comporto: bool = False
    medical_visit_hours_per_day: Decimal | None = Field(default=None, gt=0)
    qualifying_kinds: frozenset[SeriousIllnessKind] = frozenset()
    comporto_over_chain: bool = False
    prolonged: ProlongedComporto | None = None
    chain_limits: ChainComporto | None = None
    working_days: bool = False
    pay_count: PayCountRules | None = None
    short_doubled: ShortAbsenceDoubling | None = None
    vertical: VerticalLimits | None = None
    vertical_comporto_proportion: RuleProvenance | None = None
    disability: DisabilityExtension | None = None
    term_bands: tuple[SicknessTermBand, ...] = ()
    disabled_comporto_increase: Decimal | None = Field(default=None, gt=0, le=1)
    therapy_cap_share: Decimal | None = Field(default=None, gt=0)
    therapy_unpaid: bool = False
    exhausted_restart_stay_days: int | None = Field(default=None, ge=1)
    reduced_uncovered_only: bool = False
    extra_months_within_comporto: bool = False
    leave_past_comporto: LeavePastComporto | None = None

    def reduced_rate(self, dependants: int | None) -> Decimal:
        """Return the rate of a reduced day for a worker with ``dependants``.

        Returns:
            The rate of :attr:`dependants_rate` past its number of
            dependants; :attr:`reduced_integration_rate` otherwise, and when
            they are not stated.
        """
        rule = self.dependants_rate
        if rule is None or dependants is None or dependants <= rule.more_than:
            return self.reduced_integration_rate
        return rule.rate

    @property
    def scales_term(self) -> bool:
        """Whether the length of a fixed-term contract sets its sickness."""
        return (
            bool(self.term_bands)
            or self.fixed_term_comporto_share is not None
            or self.fixed_term_proportion is not None
            or self.fixed_term_paid_period is not None
            or self.fixed_term_rounded_pay is not None
            or self.fixed_term_whole is not None
            or self.fixed_term_protection_provenance is not None
        )

    def in_proportion(self, months: int | None) -> Self:
        """Return the cumulation of a fixed-term contract of ``months``.

        Returns:
            Its first bands in proportion for a contract the CCNL scales;
            the cumulation itself otherwise, and when ``months`` is unknown.
        """
        rule = self.fixed_term_proportion
        if rule is None or months is None or months > rule.months_until:
            return self
        return self.model_copy(
            update={
                "bands": (rule.band(self.bands[0], months),),
                "prolonged": rule.prolonged(self.prolonged, months),
            }
        )

    def for_paid_period(
        self,
        prior_worked_days: int | None,
        started_on: date,
        certified_until: date,
        *,
        contract_days: int | None = None,
    ) -> Self:
        """Scale the pay tiers and cap paid days under a fixed-term appointment.

        Returns:
            The ordinary bands if no paid-period clause applies; otherwise
            the first band in proportion, with its job comporto unchanged.
        """
        rule = self.fixed_term_paid_period
        if rule is None:
            return self
        return self.model_copy(
            update={
                "bands": (
                    rule.band(
                        self.bands[0],
                        prior_worked_days,
                        started_on,
                        certified_until,
                        contract_days=contract_days,
                    ),
                )
            }
        )

    def fixed_term_cap(self, months: int | None) -> int | None:
        """Return the most days a fixed-term contract of ``months`` keeps the job.

        Returns:
            The stated days, or the part of the contract; ``None`` when the
            CCNL sets neither.

        Raises:
            MissingRequiredFactError: When the CCNL sets a part of the
                contract and its planned length is not stated.
        """
        share = self.fixed_term_comporto_share
        if share is None:
            return self.fixed_term_comporto_days
        if months is None:
            msg = (
                "the CCNL sets the comporto of a fixed-term contract, and with "
                "it the end of the sick pay, as a part of its planned length: "
                "state FixedTerm.planned_months"
            )
            raise MissingRequiredFactError(
                msg,
                feature="sickness",
                remediation="State the planned length of the contract in months.",
            )
        return share.days(months)

    @model_validator(mode="after")
    def _ordered_term_bands(self) -> Self:
        months = [b.term_months_until for b in self.term_bands]
        if months != sorted(set(months)):
            msg = f"term bands must increase in months; got {months}"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _no_clause_or_a_rule(self) -> Self:
        read = self.no_hospital_clause
        if read is not None and read.location is None:
            msg = "no_hospital_clause names the articles read"
            raise ValueError(msg)
        rules = (
            self.hospital_stay,
            self.hospital_comporto,
            self.hospital_excluded_from_counts,
            self.hospital_restart_day,
            self.exhausted_restart_stay_days,
        )
        if read is not None and any(rules):
            msg = "no_hospital_clause goes with no rule on hospital stays"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _short_absences_of_the_year(self) -> Self:
        short = self.short_absences
        if short is not None and short.counted_year != "same":
            msg = "a cumulation counts the short absences of the same year"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _chain_needs_reset(self) -> Self:
        if self.comporto_over_chain and self.reset_after_days is None:
            msg = "comporto_over_chain needs reset_after_days"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _ordered_bands(self) -> Self:
        starts = [b.seniority_months_from for b in self.bands]
        full = [b.full_pay_days for b in self.bands]
        comporto = [b.comporto_days for b in self.bands]
        increasing = all(b > a for a, b in itertools.pairwise(starts)) and all(
            later >= earlier
            for values in (full, comporto)
            for earlier, later in itertools.pairwise(values)
        )
        if starts[0] != 0 or not increasing:
            msg = (
                "bands must start at 0 months, increase in seniority, never decrease"
                f" in full-pay or comporto days; got {starts}, {full}, {comporto}"
            )
            raise ValueError(msg)
        return self

    def band_of(self, months: int) -> SicknessSeniorityBand:
        """Return the band of a seniority of ``months`` completed months.

        Returns:
            The last band whose start is at most ``months``.
        """
        return [b for b in self.bands if b.seniority_months_from <= months][-1]
