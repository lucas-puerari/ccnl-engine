"""The elemento perequativo: a yearly amount for the workers paid only the CCNL."""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["EqualisationElement"]


class EqualisationElement(BaseModel):
    """A yearly amount owed to the workers of a firm without second-level pay.

    The worker in service on 1 January of a year, in a firm without
    second-level bargaining with economic content, is owed it with the pay
    of :attr:`paid_in_month` of that year, for the months served in the year
    before; the pay above the CCNL received in that year reduces it, down
    to nothing.  It is all-inclusive: out of the TFR base and of the extra
    months, of the competence of the year it is paid in (metalmeccanici
    Federmeccanica Art. 13, Unionmeccanica-Confapi Art. 48).

    Attributes:
        code: Identifier of the element in the CCNL.
        yearly: Amount of a whole year of service, in EUR.
        paid_in_month: Month of the regular run that pays it, 1-12; ``None``
            for an element paid :attr:`platform_month` after a platform.
        platform_month: Months from the one in which the unions presented the
            company or territorial platform
            (``EmployerProfile.platform_presented_on``) to the one that pays
            the element, once in the life of the platform (Industria
            turistica art. 24: "con la retribuzione relativa al settimo mese
            dalla presentazione della piattaforma"); none is owed without a
            platform.
        month_min_days: Days of service that make a month of the year
            before ("la frazione di mese superiore a 15 giorni", 16).
        yearly_by_level: Amount by level code, in place of :attr:`yearly`
            (Turismo art. 13 c. 10: A and B 186, 1-3 158...).
        paid_in_year: The only year it is paid in, ``None`` for every year.
        paid_from_year: First year the element is payable, if specified.
        paid_until_year: Last year the element is payable, if specified.
        floor: The least the element pays, for a share of a whole year,
            while the pay above the CCNL leaves :attr:`taper_until` at
            least this much (metalmeccanica cooperative art. 13 from 2026:
            "non inferiore ad € 200" up to a differential of 650).
        taper_until: The pay above the CCNL at which the element ends; above
            ``taper_until - floor`` it pays the difference, so the floor
            tapers to nothing (art. 13: "la differenza tra 850€ ed il
            differenziale calcolato").
        in_service_month_before: Whether it is owed to the worker in service
            in the month before its month with at least six months of
            service, and never at a termination (Turismo art. 13 c. 5),
            instead of the worker in service on 1 January.
        part_time_proportional: Whether a part-time worker is owed it in
            proportion to the hours (Turismo art. 13 c. 6).
        individual_excludes: Whether any individual element of the worker
            closes it instead of reducing it (Uniontessile art. 12 bis: "che
            non percepiscono altri trattamenti economici individuali").
        bargaining_year_before: Whether the second-level bargaining that
            closes it is the one in force in the year before (Confapi art.
            48), ``False`` for the year it is paid in (Uniontessile art. 12
            bis: "aziende prive della contrattazione aziendale").
        settled_on_termination: Whether a termination run before its month
            pays it with the final settlement; ``False`` pays it only in the
            regular run of its month.
        reference_year_before: Whether service is counted in the year before
            payment (the default) rather than the year of payment.
        reference_from_month: When set, count the twelve months from this
            month of the year before payment through the month before payment
            instead of a calendar year. Use the actual end of employment.
        second_level_difference: Offset only economic second-level treatments
            over that reference period, rather than individual elements.
        second_level_paid_fact: Read only the worker's actual qualifying pay
            (``PeriodFacts.qualifying_second_level_paid``) for a second-level
            difference, not unrelated company or territorial elements.
        in_service_payment_month: Require service in the payment month instead
            of on 1 January; do not settle on termination before payment.
        deduct_individual: Whether individual pay reduces the yearly amount.
        worked_days: Whether the share of the reference year is its days of
            employment less the unpaid absence days
            (``PriorYearTaxFacts.unpaid_absence_days``) over the days of the
            year, "in proporzione alle giornate di effettiva prestazione"
            (Turismo art. 13 c. 5), instead of its months over twelve.
        protected_months_only: Whether a month lost to an absence the clause does
            not protect is not served (``PriorYearTaxFacts``
            ``.unprotected_absence_months``; Telecomunicazioni art. 56 c. 3: "a tal
            fine vengono fatti salvi" the permits of L. 104/1992, the maternity
            leave, the permits of art. 7 D.Lgs. 119/2011 and the pregnancy at
            risk).
        employer_option: Whether the employer option ``guarantee_element``
            settles it in cash, as welfare or not at all (Turismo art. 13
            cc. 10, 11 and 13).
        welfare_yearly: The welfare amount the option ``welfare`` gives in
            its place, in proportion to a part time (Turismo art. 13 c. 11:
            140); ``None`` for the amount of the element itself.
        termination_ratei: Whether a termination run also pays the months
            of its own year up to the last day, when that year is the
            element's competence year (Igiene ambientale art. 2 lett. C
            c. 13: "per l'anno solare in corso, i ratei mensili").
        local_for_seasonal_business: Whether a seasonal business (option
            ``seasonal_business``) owes it only by a local or company
            agreement, stated with the option ``guarantee_element`` (Turismo
            art. 11 c. 8: "Salvo diverse intese locali o aziendali, per le
            aziende stagionali [...] inapplicabilità delle disposizioni
            inerenti il premio di risultato"), but in the sub-sectors out of
            the seasonal supplement kept in its place.
        permanent_only: Whether a fixed-term worker is not owed it
            (Telecomunicazioni art. 56 c. 1: "ai dipendenti assunti a tempo
            indeterminato"); an apprentice is a permanent worker.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(min_length=1)
    yearly: Decimal | None = Field(default=None, gt=0)
    yearly_by_level: dict[str, Decimal] = Field(default_factory=dict)
    paid_in_year: int | None = None
    paid_from_year: int | None = None
    paid_until_year: int | None = None
    floor: Decimal | None = Field(default=None, gt=0)
    taper_until: Decimal | None = Field(default=None, gt=0)
    in_service_month_before: bool = False
    part_time_proportional: bool = False
    individual_excludes: bool = False
    settled_on_termination: bool = True
    bargaining_year_before: bool = True
    reference_year_before: bool = True
    reference_from_month: int | None = Field(default=None, ge=1, le=12)
    second_level_difference: bool = False
    second_level_paid_fact: bool = False
    in_service_payment_month: bool = False
    deduct_individual: bool = True
    paid_in_month: int | None = Field(default=None, ge=1, le=12)
    platform_month: int | None = Field(default=None, ge=1)
    month_min_days: int = Field(default=16, ge=1, le=31)
    worked_days: bool = False
    protected_months_only: bool = False
    employer_option: bool = False
    welfare_yearly: Decimal | None = Field(default=None, gt=0)
    termination_ratei: bool = False
    local_for_seasonal_business: bool = False
    permanent_only: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _one_amount(self) -> Self:
        if (self.yearly is None) == (not self.yearly_by_level):
            msg = f"element {self.code}: set yearly or yearly_by_level, not both"
            raise ValueError(msg)
        if (self.paid_in_month is None) == (self.platform_month is None):
            msg = f"element {self.code}: set paid_in_month or platform_month, not both"
            raise ValueError(msg)
        if (self.floor is None) != (self.taper_until is None):
            msg = f"element {self.code}: floor and taper_until come together"
            raise ValueError(msg)
        return self
