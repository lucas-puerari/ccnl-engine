"""Absences a CCNL names by their reason: paid in part, or out of the seniority.

Unionmeccanica-Confapi art. 58 bis (ipotesi of 4 June 2026, PDF p. 30): the
leave for the sickness of a child of at most 4 years (D.Lgs. 151/2001 art.
47, unpaid by law) earns, for at most 3 days a year, "una indennità a carico
azienda pari al 50% della normale retribuzione" from 1 January 2027, 80%
from 1 January 2028.  An ``AbsenceEvent`` of that reason deducts the pay of
its hours less that share.

Multiservizi art. 34 point 2: the hours an operaio loses on the first day of a
suspension not warned of in time are paid "il 70% della retribuzione tabellare",
so the share is of that element alone, the deduction of the whole pay.

Autoscuole art. 23 E-F: an unpaid leave "senza decorrenza di anzianità".  An
``AbsenceEvent`` of that reason suspends the accrual
(:mod:`italian_payroll_engine.absence.named.rules`).  Past the leave of art. 23 A the
employment "rimane sospeso, salvo la decorrenza dell'anzianità agli effetti
del preavviso e del T.F.R." (c. 11): the TFR accrues on the pay deducted.

Comparto Sanità 2022-2024 art. 57: a strike takes off "la retribuzione di cui al
comma 2, lett. b)", the pay of the overtime hour, and not the whole monthly pay
an unpaid day takes off (``AbsenceRules.base_excluded``).
"""

from __future__ import annotations

import itertools
from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

__all__ = ["AbsenceReason", "PaidShare", "paid_share"]


class PaidShare(BaseModel):
    """The share of the pay of an absence the employer pays from a day.

    Attributes:
        valid_from: First day of the absence the share holds for.
        share: Share of the normal pay paid, above 0 and at most 1.
        base: The monthly elements the share is of, when not the whole pay.
        service_needed: Whether a whole working day of the absence earns none of
            the allowances prorated by the service
            (``AbsenceRules.service_prorated_allowances``): Sanità privata art.
            34 n. 8, "salva la presenza in servizio per almeno due ore".  The
            other elements are then paid whole.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    share: Decimal = Field(gt=Decimal(0), le=Decimal(1))
    base: HourlyBaseMethod | None = None
    service_needed: bool = False

    @model_validator(mode="after")
    def _whole_but_for_the_service(self) -> Self:
        """Require the whole pay where only the service allowances are lost.

        Returns:
            The share.

        Raises:
            ValueError: When a part of the pay, or of some elements, is paid.
        """
        if self.service_needed and (self.share != 1 or self.base is not None):
            msg = "service_needed is for an absence otherwise paid whole"
            raise ValueError(msg)
        return self


class AbsenceReason(BaseModel):
    """An absence of a reason the CCNL pays in part or keeps out of the seniority.

    Attributes:
        reason: The ``AbsenceEvent.reason`` code, lower snake case.
        shares: The shares from their days, in increasing order; none for an
            unpaid leave.
        suspends_accrual: Whether the days are out of the seniority for every
            institute, the ratei and the ferie among them.
        tfr_accrues: Whether the TFR accrues all the same, on the pay the
            days deduct.
        accrues_unpaid: An unpaid absence that retains accrual for all institutes.
        retains_seniority: Whether unpaid leave excludes the extra-month and
            ferie accrual but preserves seniority for the other institutes.
        categories: The worker categories the shares are for; empty for all.
        roles: The worker roles the shares are for; empty for all.
        valid_until: Exclusive end date of a superseded absence clause.
        longest_days: Calendar days of one absence covered by the share or
            unpaid protection, when the clause caps the permitted span.
        approved_leave_months: Maximum calendar months of an approved unpaid
            leave. Stating its reason confirms eligibility and approval.
        hourly_base: Whether the days divide the pay of the hourly base,
            where the clause on the other absences names more elements.
        individual_codes: Individual elements that pay holds, in place of the
            general rule on them; ``None`` for the general rule.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    reason: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    shares: tuple[PaidShare, ...] = ()
    suspends_accrual: bool = False
    tfr_accrues: bool = False
    accrues_unpaid: bool = False
    retains_seniority: bool = False
    categories: tuple[WorkerCategory, ...] = ()
    roles: frozenset[str] = frozenset()
    valid_until: date | None = None
    longest_days: int | None = Field(default=None, ge=1)
    approved_leave_months: int | None = Field(default=None, ge=1)
    hourly_base: bool = False
    individual_codes: tuple[str, ...] | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_effect(self) -> Self:
        if self.individual_codes is not None and not self.hourly_base:
            msg = "individual_codes needs hourly_base"
            raise ValueError(msg)
        if self.approved_leave_months is not None and not self.suspends_accrual:
            msg = "approved unpaid leave must suspend accrual"
            raise ValueError(msg)
        if self.retains_seniority and (not self.suspends_accrual or self.tfr_accrues):
            msg = "retained seniority needs suspended accrual without TFR pay"
            raise ValueError(msg)
        effects = (
            bool(self.shares),
            self.suspends_accrual,
            self.hourly_base,
            self.accrues_unpaid,
        )
        if sum(effects) != 1:
            msg = (
                "an absence reason has shares, suspends or retains accrual, "
                "or divides the hourly base, one of the four"
            )
            raise ValueError(msg)
        if self.tfr_accrues and not (self.suspends_accrual or self.accrues_unpaid):
            msg = "tfr_accrues needs an unpaid accrual reason"
            raise ValueError(msg)
        if not self.shares and (self.categories or self.roles):
            msg = "categories and roles are for a reason with shares"
            raise ValueError(msg)
        self._check_maximum_span()
        days = [s.valid_from for s in self.shares]
        if any(b <= a for a, b in itertools.pairwise(days)):
            msg = f"paid absence shares must increase in date; got {days}"
            raise ValueError(msg)
        return self

    def _check_maximum_span(self) -> None:
        """Check that a maximum span is allowed for this reason.

        Raises:
            ValueError: When the reason neither pays nor suspends accrual.
        """
        if self.longest_days is not None and not (self.shares or self.suspends_accrual):
            msg = "a maximum span requires paid leave or suspended accrual"
            raise ValueError(msg)


def paid_share(
    paid: tuple[AbsenceReason, ...], reason: str | None, day: date
) -> PaidShare | None:
    """Return the share of the pay of an absence of ``reason`` on ``day``.

    Returns:
        The share in force on ``day`` for the reason; ``None`` for an absence
        without a reason, of a reason the CCNL does not pay, or before its
        first share.
    """
    rule = next((p for p in paid if p.reason == reason), None)
    shares = [] if rule is None else [s for s in rule.shares if s.valid_from <= day]
    return shares[-1] if shares else None
