"""What a CCNL adds to the INAIL pay of a work injury, and its bands."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.insured.injury.fund.models import (
    DirectFundOffset,
)
from italian_payroll_engine.absence.insured.injury.hourly.rules import (
    HourlyInjuryIntegration,
)
from italian_payroll_engine.absence.insured.insurer.models import (
    InsurerBand,
    check_bands,
)
from italian_payroll_engine.absence.insured.payer.models import InjuryAdvanceShare
from italian_payroll_engine.absence.insured.term.models import FixedTermInjury
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.sickness.window.rules import day_after_months
from italian_payroll_engine.types import present

#: Categories whose seniority bands a CCNL states: executives have their own.
_BANDED = (WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO)


class InjuryIntegrationBand(BaseModel):
    """Share of the pay the CCNL tops the INAIL indemnity up to, from a day.

    ``day_from`` counts from day 0, ``month_from`` whole
    months from the following day, when the top-up starts
    (Commercio art. 12); a band has one start. ``rate`` holds until the next.
    ``open_point`` marks open treatment (Metalmeccanica arts. 71 and 86).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int | None = Field(default=None, ge=1)
    month_from: int | None = Field(default=None, ge=1)
    rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    open_point: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def _check_start(self) -> Self:
        if (self.day_from is None) is (self.month_from is None):
            msg = "an injury integration band starts from a day or from a month"
            raise ValueError(msg)
        return self

    def starts_on(self, injury_on: date) -> date:
        """Return the first day of the band for an injury of ``injury_on``.

        Returns:
            ``day_from`` days after the injury, or ``month_from`` calendar
            months after the day that follows it.
        """
        if self.month_from is not None:
            return day_after_months(injury_on + timedelta(days=1), self.month_from)
        return injury_on + timedelta(days=present(self.day_from))


class InjurySeniorityBands(BaseModel):
    """The top-up bands of the workers of one seniority band.

    Chimica art. 40 C: "intera retribuzione netta per tre mesi e alla metà
    di essa per successivi cinque mesi" up to three years of service, four
    and six up to six, five and seven over; a work injury is counted apart
    from the sickness ("non sono cumulabili").

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            bands apply; ``0`` for the first.
        bands: The top-up by day of the injury, the last ``0`` ending it.
        categories: Legal worker categories covered, ``None`` for everybody.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    bands: tuple[InjuryIntegrationBand, ...] = Field(min_length=1)
    categories: frozenset[WorkerCategory] | None = Field(default=None, min_length=1)


class InjuryExtraMonthBand(BaseModel):
    """Days of a work injury that accrue the extra months, by seniority.

    Lavoro domestico art. 39: 10, 45 or 180 days by seniority.

    Attributes:
        seniority_months_from: First month of the band, ``0`` for the first.
        days: Days that accrue the ratei.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    days: int = Field(ge=1)


def seniority_band(
    bands: tuple[InjurySeniorityBands, ...],
    months: int | None,
    category: WorkerCategory | None = None,
) -> InjurySeniorityBands:
    """Return the latest applicable seniority band for the worker.

    Returns:
        The last band whose start is at most ``months`` for ``category``.
    """
    selected_category = category or WorkerCategory.OPERAIO
    matching = [
        b for b in bands if b.categories is None or selected_category in b.categories
    ]
    return [b for b in matching if b.seniority_months_from <= (months or 0)][-1]


class InjuryRules(BaseModel):
    """What a CCNL adds to the statutory pay of a work injury.

    Attributes:
        carenza_rate: Share of the pay the employer pays for the days of
            the waiting period, ``None`` for the statutory 60%.
        waiting_shares: That share on each day after the injury day, the last
            for the rest, in place of ``carenza_rate``.
        normal_pay: Whether those shares and the ``integration_bands`` are of
            the minimum, the seniority and the individual increases alone.
        base_pay_only: Whether the target excludes seniority and all allowances.
        prior_net_pay: Whether the target uses average monthly net pay before
            the injury instead of current ordinary pay.
        excluded: Codes of the elements ``carenza_rate`` and the bands leave out,
            after the first ``excluded_after_days`` from the injury.
        integration_rate: Share of the pay the top-up reaches, ``None`` for none.
        integration_follows_indemnity: Whether no top-up is due for an injury
            INAIL refuses (:mod:`.refusal.rules`).
        average_pay: Whether that share is of INAIL's average daily pay.
        integration_bands: The top-up by day, in place of one
            ``integration_rate`` (DMO art. 172: 90% to the 20th day, then 100%).
        after_probation: Whose treatment starts after the probation:
            ``everyone`` (Autoscuole art. 23 D: "Ai lavoratori non in prova"),
            ``apprentices`` (Federmeccanica annex, art. 10) or ``None``.
        apprentice_bands: An apprentice's ``integration_bands`` (art. 189: 80%, 90%).
        apprentice_as_qualified: Whether an apprentice reaches the net treatment
            of a qualified worker of the level (:mod:`.qualified`).
        seniority_bands: The ``integration_bands`` by the seniority on the
            injury day, in place of one set (Chimica art. 40 C: 3, 4 or 5
            months in full, then 5, 6 or 7 at half).
        net_basis: Whether the measures are of the net pay.
        direct_fund_offset: Limits when a fund pays part of the top-up directly.
        insurer_code: Insurer whose advance is identified on the payslip.
        insurer_net_basis: Whether to deduct employee contributions from the
            insurer's ordinary basis and gross up the employer's average top-up.
        advanced: Whether the employer advances the injury indemnity on the
            payslip (and claims it back from INAIL).
        advanced_from: First day of an injury it advances (Portieri art. 112 c. 2:
            "Dagli infortuni verificatisi a partire dal 1° gennaio 2026").
        advanced_permanent_only: Whether to permanent workers only.
        requires_advance_authorisation: Whether the employer must state
            INAIL authorisation before advancing the indemnity.
        advanced_shares: The share it advances by day, in place of the whole.
        advanced_to_recovery: Whether it goes on advancing it after the last
            band, at ``0``, which else ends the advance too (Gomma art. 39,
            chiarimento 1: "L'azienda anticiperà ai lavoratori, anche se in
            prova, le indennità a carico dell'Inail").
        not_fixed_term: Whether a fixed-term worker has the pay of the law alone
            (Telecomunicazioni art. 37: "contratto a tempo indeterminato").
        fixed_term: The days a fixed-term worker has the first band for.
        february_wage: Whether the bands are of the contractual wage of 1 February.
        conventional_wage: Whether to use only the stated ministerial daily wage.
        reference_wage_per_insured_day: Whether to compare the reference wage
            with the indemnity on each insured calendar day.
        reference_daily_wage: Resolved daily reference used for this run.
        holiday: Target of a covered holiday during the injury, if any.
        hourly_integration: The daily treatment of an operaio paid by the
            hour, by coefficients of the hourly base, beside the top-up.
        inail_indemnity: Whether INAIL pays the temporary indemnity; ``False``
            for the employees of the State it insures in the gestione per
            conto dello Stato, whom the employer pays in full instead.
        inail_by_employer: Whether the agreement spans both insurance regimes
            and the employer's INAIL position determines the indemnity.
        extra_months_until: The last day of the injury, the day of the
            injury being the first, that accrues the ratei of the extra
            months; ``None`` when it accrues them throughout (Commercio art.
            193: "resta esclusa la maturazione [...] di tutti gli istituti
            contrattuali" after the 180th day).
        extra_month_bands: Those days by the seniority on the injury day,
            counted over the injuries of 365 days, in place of one limit.
        extra_months_withheld: Whether the part of the INAIL indemnity for
            the ratei of the extra months is withheld when they are paid, and
            that for the ferie as they are taken (Autoscuole art. 23 D c. 5).
        whole_indemnity_kept: Whether the worker keeps the whole INAIL
            indemnity, those parts included, on the days it is above the
            treatment, and is not paid them on the others (Logistica art. 63
            B cc. 8-9).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    holiday: SicknessHoliday | None = None
    extra_months_until: int | None = Field(default=None, ge=1)
    extra_month_bands: tuple[InjuryExtraMonthBand, ...] = ()
    inail_indemnity: bool = True
    inail_by_employer: bool = False
    insurer_waiting_days: int | None = Field(default=None, ge=0)
    insurer_bands: tuple[InsurerBand, ...] = ()
    insurer_daily_divisor: int | None = Field(default=None, ge=1)
    insurer_code: Literal["inail", "enpaia"] = "inail"
    insurer_net_basis: bool = False
    insurer_until_months: int | None = Field(default=None, ge=1)
    extra_months_withheld: bool = False
    whole_indemnity_kept: bool = False
    shared_comporto: bool = False
    comporto_extensions: frozenset[SeriousIllnessKind] = frozenset()
    carenza_rate: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(1))
    waiting_shares: tuple[Decimal, ...] = ()
    normal_pay: bool = False
    base_pay_only: bool = False
    prior_net_pay: bool = False
    excluded: tuple[str, ...] = ()
    excluded_after_days: int = Field(default=0, ge=0)
    integration_rate: Decimal | None = Field(default=None, gt=Decimal(0), le=Decimal(1))
    integration_follows_indemnity: bool = False
    average_pay: bool = False
    integration_bands: tuple[InjuryIntegrationBand, ...] = ()
    apprentice_bands: tuple[InjuryIntegrationBand, ...] = ()
    apprentice_as_qualified: bool = False
    after_probation: Literal["everyone", "apprentices"] | None = None
    seniority_bands: tuple[InjurySeniorityBands, ...] = ()
    hourly_integration: HourlyInjuryIntegration | None = None
    net_basis: bool = False
    direct_fund_offset: DirectFundOffset | None = None
    advanced: bool = False
    advanced_from: date | None = None
    advanced_permanent_only: bool = False
    requires_advance_authorisation: bool = False
    advanced_shares: tuple[InjuryAdvanceShare, ...] = ()
    advanced_to_recovery: bool = False
    not_fixed_term: bool = False
    fixed_term: FixedTermInjury | None = None
    february_wage: bool = False
    conventional_wage: bool = False
    reference_wage_per_insured_day: bool = False
    reference_daily_wage: Decimal | None = Field(default=None, gt=0)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_integration(self) -> Self:
        if self.integration_bands and self.integration_rate is not None:
            msg = "an injury top-up has an integration_rate or bands, not both"
            raise ValueError(msg)
        if self.apprentice_bands and not self.integration_bands:
            msg = "apprentice injury bands replace integration bands"
            raise ValueError(msg)
        starts = [b.seniority_months_from for b in self.seniority_bands]
        if starts and (self.integration_rate is not None or self.integration_bands):
            msg = "injury seniority bands replace the top-up"
            raise ValueError(msg)
        self._check_categories()
        if self.waiting_shares and self.carenza_rate is not None:
            msg = "the waiting days have a carenza_rate or waiting_shares, not both"
            raise ValueError(msg)
        check_bands(self.insurer_bands, self.insurer_waiting_days)
        self._check_extra_months()
        self._check_advance()
        self._check_average()
        self._check_fixed_term()
        for bands in (
            self.integration_bands,
            self.apprentice_bands,
            *(b.bands for b in self.seniority_bands),
        ):
            order = [(b.month_from or 0, b.day_from or 0) for b in bands]
            if order != sorted(set(order)):
                msg = f"injury integration bands must be in order; got {order}"
                raise ValueError(msg)
        return self

    def _check_categories(self) -> None:
        if not self.seniority_bands:
            return
        for category in _BANDED:
            bands = [
                b
                for b in self.seniority_bands
                if b.categories is None or category in b.categories
            ]
            starts = [b.seniority_months_from for b in bands]
            if starts != sorted(set(starts)) or starts[:1] != [0]:
                msg = f"injury seniority bands overlap or lack month 0 for {category}"
                raise ValueError(msg)
            if len({b.categories is None for b in bands}) > 1:
                msg = f"injury seniority bands mix general and category for {category}"
                raise ValueError(msg)

    def _check_fixed_term(self) -> None:
        bands = self.integration_bands
        if self.fixed_term is not None and (not bands or bands[-1].rate):
            msg = "a fixed-term worker is topped up by bands that end at 0"
            raise ValueError(msg)

    def _check_average(self) -> None:
        if self.average_pay and (self.integration_rate is None or self.net_basis):
            msg = "the average daily pay of INAIL needs a gross integration_rate"
            raise ValueError(msg)

    def _check_advance(self) -> None:
        if self.advanced_from is not None and not self.advanced:
            msg = "advanced_from is the first day of an advance"
            raise ValueError(msg)
        starts = [s.day_from for s in self.advanced_shares]
        if starts and (
            not self.advanced
            or self.extra_months_withheld
            or starts != sorted(set(starts))
            or starts[0] != 1
        ):
            msg = (
                "injury advance shares need an advance with no part withheld later, "
                f"from day 1 up; got {starts}"
            )
            raise ValueError(msg)

    def _check_extra_months(self) -> None:
        if self.whole_indemnity_kept and self.extra_months_withheld:
            msg = "the ratei INAIL pays are withheld later or never paid, not both"
            raise ValueError(msg)
        starts = [b.seniority_months_from for b in self.extra_month_bands]
        if starts and (
            self.extra_months_until is not None
            or starts != sorted(set(starts))
            or starts[0] != 0
        ):
            msg = (
                "injury extra-month bands replace extra_months_until, from 0 "
                f"months up; got {starts}"
            )
            raise ValueError(msg)

    def for_worker(
        self,
        *,
        apprentice: bool,
        seniority_months: int | None = None,
        category: WorkerCategory | None = None,
    ) -> InjuryRules:
        """Return the rules of the worker, with the apprentice bands if any.

        Returns:
            These rules, or a copy whose bands are the apprentice bands, or
            the bands of the seniority band of ``seniority_months`` (the
            first when unknown).
        """
        if self.seniority_bands:
            bands = seniority_band(
                self.seniority_bands, seniority_months, category
            ).bands
            update = {"integration_bands": bands, "seniority_bands": ()}
            return self.model_copy(update=update)
        if not (apprentice and self.apprentice_bands):
            return self
        return self.model_copy(update={"integration_bands": self.apprentice_bands})
