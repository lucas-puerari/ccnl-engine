"""The one-off amounts (una tantum) a CCNL renewal pays for its vacancy."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "PartTimeShares",
    "UnaTantum",
    "UnaTantumInstallment",
    "UnaTantumReadings",
]


class PartTimeShares(BaseModel):
    """The flat share a clause pays a part time, whatever its exact hours.

    Attributes:
        share: Share of the full-time amount.
        above_monthly_hours: Hours of a month above which
            :attr:`above_share` applies.
        above_share: Share of a part time above those hours.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    share: Decimal = Field(gt=0, le=1)
    above_monthly_hours: Decimal = Field(gt=0)
    above_share: Decimal = Field(gt=0, le=1)


class UnaTantumInstallment(BaseModel):
    """One payment of an una tantum: its month and its amount by level.

    Attributes:
        paid_in: First day of the month whose regular run pays it; ``None``
            when the agreement gives no payment month. In that case the caller
            requests payment by stating the installment's required role in
            this run only.
        amounts: Gross amount by level code, for a full-time worker who
            meets the condition in full.
        subsector_amounts: Those amounts by sub-sector
            (``EmployerProfile.subsector``), in place of :attr:`amounts`,
            when every sub-sector has a table of its own (Autostrade 26 June
            2026: the five sections); a level out of a table is owed none.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    paid_in: date | None = None
    amounts: dict[str, Decimal] = Field(default_factory=dict)
    subsector_amounts: dict[str, dict[str, Decimal]] = Field(default_factory=dict)
    required_role: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def _check(self) -> Self:
        if self.paid_in is not None and self.paid_in.day != 1:
            msg = "an installment is paid in a month: paid_in is its first day"
            raise ValueError(msg)
        if self.paid_in is None and self.required_role is None:
            msg = "a monthless installment needs a caller-requested role"
            raise ValueError(msg)
        if bool(self.amounts) == bool(self.subsector_amounts):
            msg = "an installment has one table, or one for each sub-sector"
            raise ValueError(msg)
        tables = (*self.subsector_amounts.values(),) or (self.amounts,)
        if not all(t and min(t.values()) > 0 for t in tables):
            msg = "an installment has an amount above zero for each level it pays"
            raise ValueError(msg)
        return self


class UnaTantumReadings(BaseModel):
    """The clauses that settle how the engine pays an una tantum.

    The engine counts a month of the covered period from
    :attr:`UnaTantum.month_min_days` days of service, whatever the absences;
    reduces a part time by its hours; and taxes the share of the covered
    months of earlier years apart, as arrears.  Every una tantum states the
    clause of each reading (the resolved engine limitation
    ``una_tantum_readings``).

    Attributes:
        months: The counting of the months of service.
        part_time: The share of a part-time worker.
        taxation: The months the una tantum pays for, which make it arrears
            of the earlier years they belong to.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    months: RuleProvenance
    part_time: RuleProvenance
    taxation: RuleProvenance


class UnaTantum(BaseModel):
    """An una tantum of a renewal, for the months its contract was vacant.

    The worker in service when an installment is paid is owed it in full
    when hired before :attr:`covers_from`, and a share of it, the months of
    service in the covered period over its months (or the explicit accrual
    denominator), when hired within it; a
    worker hired after :attr:`covers_until` is owed nothing.  Part-time
    workers are owed it in proportion to their hours.  The share of the
    covered months of earlier years is taxed apart (art. 17 c. 1 lett. b
    TUIR), the rest with the run; it enters the INPS base, not the TFR base.

    Attributes:
        code: Identifier of the una tantum in the CCNL.
        covers_from: First day of the vacancy it pays for.
        covers_until: Last day of the vacancy it pays for.
        month_min_days: Days of service that make a month of the covered
            period (ANAV: "la frazione superiore ai 15 giorni", 16).
        hired_by_day: Day of the month by which a worker hired in the
            covered period must start for that month to count (Legno
            Federlegno 3 September 2026: "per i lavoratori assunti fino al
            giorno 15 del mese la quota afferente al mese è dovuta al 100%,
            per i lavoratori assunti dal giorno 16 non è dovuta"), in place
            of :attr:`month_min_days`; ``None`` without such a rule.
        accrual_denominator: Divisor for each qualifying month, when the
            clause specifies fixed twelfths instead of the covered-month share.
            ``None`` uses the number of covered months.
        in_service_on: Day the worker must be in service on (the signing
            of the agreement), ``None`` when the text sets none.
        permanent_only: Whether a fixed term is not owed it (Poste
            Allegato 10: "esclusivamente al personale con contratto a tempo
            indeterminato").  An apprentice is: the apprenticeship "è un
            contratto di lavoro a tempo indeterminato" (art. 41 c. 1 D.Lgs.
            81/2015).
        apprentice_pay_level: Whether an apprentice on a track below the
            destination level is owed the amount of the level the
            apprenticeship pays in the run of the installment, not that of
            the destination (Terziario Confesercenti 22 March 2024: "in
            misura riproporzionata in base al trattamento economico").
        apprentice_share: Share of the amounts an apprentice is owed (Pulizia
            artigianato 17 December 2025: "nella misura del 70%"), ``None``
            without one.
        part_time_shares: The flat shares of a part time, in place of its
            hours (Autostrade 26 June 2026: 60%, 70% above 80 hours a month).
        paid_on_exit: Whether the last month of the employment pays the
            installments still to come (Pulizia artigianato: "anche in caso
            di dimissioni o licenziamento").
        exit_causes: The ends :attr:`paid_on_exit` is for (Proprietari di
            fabbricati art. 147 c. 5: "a seguito di licenziamento"), the
            others leaving the later installments unpaid; empty for every end.
        period_reductions: Whether the clause reduces it for the unpaid
            absences, the part time and the agreed reductions of hours of
            the covered period: the months the worker lost to them are
            :attr:`~italian_payroll_engine.employment.inputs.Employment.una_tantum_reduced_months`,
            and the hours of the run do not reduce it.  With
            :attr:`part_time_shares` those months leave the part time out.
        whole_in_service: Whether every worker in service in the month of an
            installment is owed it whole, whatever the hire (Autoscuole 18
            November 2026, art. 50: amounts by level, no period and no
            reduction).  The covered period sets the taxation alone; the
            part time still reduces it.
        subsectors: Sub-sectors (``EmployerProfile.subsector``) it is for, the
            others being owed none of it (Industria turistica 21 December
            2024: 320 euro in three months for the travel firms); empty for
            every sub-sector.
        excluded_subsectors: Sub-sectors it leaves out (the same agreement:
            the 450 euro of every other firm).
        installments: Its payments, in date order.
        provenance: The clause.
        readings: The clauses of the readings the engine pays it with.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(min_length=1)
    covers_from: date
    covers_until: date
    month_min_days: int = Field(default=15, ge=1, le=31)
    hired_by_day: int | None = Field(default=None, ge=1, le=31)
    accrual_denominator: int | None = Field(default=None, ge=1)
    in_service_on: date | None = None
    permanent_only: bool = False
    apprentice_pay_level: bool = False
    apprentice_share: Decimal | None = Field(default=None, gt=0, le=1)
    part_time_shares: PartTimeShares | None = None
    paid_on_exit: bool = False
    exit_causes: tuple[TerminationCause, ...] = ()
    period_reductions: bool = False
    whole_in_service: bool = False
    subsectors: tuple[str, ...] = ()
    excluded_subsectors: tuple[str, ...] = ()
    installments: tuple[UnaTantumInstallment, ...] = Field(min_length=1)
    provenance: RuleProvenance
    readings: UnaTantumReadings

    def covers_subsector(self, subsector: str | None) -> bool:
        """Return whether an employer of ``subsector`` owes the una tantum.

        Returns:
            ``False`` for one of other sub-sectors, for one of any when
            ``subsector`` is ``None``, and for an excluded sub-sector.
        """
        if self.subsectors:
            return subsector in self.subsectors
        return subsector not in self.excluded_subsectors

    @model_validator(mode="after")
    def _check(self) -> Self:
        if self.covers_until < self.covers_from:
            msg = "covers_until precedes covers_from"
            raise ValueError(msg)
        if self.subsectors and self.excluded_subsectors:
            msg = "an una tantum states subsectors or excluded_subsectors, not both"
            raise ValueError(msg)
        conditions = (
            self.period_reductions,
            self.permanent_only,
            self.in_service_on,
            self.hired_by_day,
            self.accrual_denominator,
            self.apprentice_share,
            self.part_time_shares,
            self.paid_on_exit,
        )
        if self.whole_in_service and any(conditions):
            msg = "whole_in_service takes no other condition or reduction"
            raise ValueError(msg)
        if self.exit_causes and not self.paid_on_exit:
            msg = "exit_causes say which ends paid_on_exit is for"
            raise ValueError(msg)
        if self.apprentice_share is not None and self.apprentice_pay_level:
            msg = "an apprentice is owed a share or the amount of a lower level"
            raise ValueError(msg)
        roles = [i.required_role for i in self.installments if i.paid_in is None]
        if len(roles) != len(set(roles)):
            msg = "a monthless role may request only one installment"
            raise ValueError(msg)
        days = [i.paid_in for i in self.installments if i.paid_in is not None]
        if days != sorted(set(days)) or any(day <= self.covers_from for day in days):
            msg = (
                "installments are paid in order, once a month, after the vacancy starts"
            )
            raise ValueError(msg)
        return self
