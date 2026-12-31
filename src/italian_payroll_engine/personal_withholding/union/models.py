"""The union dues a CCNL has the employer withhold on a signed delegation.

The CCNL sets a share of the worker's pay table, on the delegation the
worker signs: FIPE art. 53 and Turismo art. 47, "non [...] inferiore all'1%
della paga base e contingenza in atto al primo gennaio di ciascun anno e
per 14 mensilità"; Sanità privata AIOP-ARIS art. 80, "l'1% della paga base
e contingenza per 12 mensilità"; Gas acqua art. 8, "l'1% sui minimi
tabellari integrati".  The bundle base salary is the paga base with the
contingenza (the minimi tabellari integrati in Gas acqua).  Where the
contingenza is a fixed allowance of its own (Multiservizi art. 61, "l'1%
della retribuzione tabellare e indennità di contingenza per 14
mensilità"), the rule names it among the allowances of the base.  Commercio
art. 35 sets no share: "la lettera di delega conterrà l'indicazione
dell'ammontare del contributo da trattenere", so the caller states it
(``Employment.union_dues_amount``).
Metalmeccanica Federmeccanica art. 7 (22 November 2025, p. 36) takes "l'1% del
minimo tabellare in vigore nel mese di giugno di ciascun anno, per tredici
mensilità", and the amount of a year "avrà decorrenza dal successivo mese di
luglio".  Chimica-farmaceutica art. 56 (19 July 2018, p. 140) takes "l'1% da
calcolare sul TEM in vigore al 31 dicembre dell'anno precedente".

An amount stated under a CCNL with a share is the one agreed in its place, as by
a condition in force in the firm or a territorial agreement.  It is fixed: the
caller updates it when the agreed amount changes.
"""

from __future__ import annotations

from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["UnionDues", "UnionDuesReference"]

_JUNE = 6


class UnionDuesReference(StrEnum):
    """The date the base salary of the dues is read on.

    Attributes:
        MONTH: The competence date of the run.
        JANUARY: 1 January of the year of the run ("in atto al primo
            gennaio di ciascun anno").
        JUNE: 1 June of the year of the run from July on, of the year before
            until June.
        DECEMBER: 31 December of the year before.
    """

    MONTH = "month"
    JANUARY = "january"
    JUNE = "june"
    DECEMBER = "december"

    def on(self, day: date) -> date:
        """Return the date the base salary of a run is read on.

        Returns:
            The date for a run of the competence ``day``.
        """
        if self is UnionDuesReference.JANUARY:
            return date(day.year, 1, 1)
        if self is UnionDuesReference.JUNE:
            return date(day.year - (day.month <= _JUNE), _JUNE, 1)
        if self is UnionDuesReference.DECEMBER:
            return date(day.year - 1, 12, 31)
        return day


class UnionDues(BaseModel):
    """The union dues the employer withholds on a signed delegation.

    Attributes:
        rate: Share of the base salary, a series by date (``0.01``); the
            least where the CCNL lets the union set more; ``None`` when the
            CCNL leaves the amount to the delegation.
        reference: The date the base salary is read on.
        payments: The yearly payments that bear the dues: 12, the monthly
            payslips; 13 and 14 add the tredicesima and the quattordicesima
            the runs pay.
        allowances: Codes of the fixed allowances the base also counts, at
            the amount the run pays them (a frozen contingenza has one
            value at every date), unless ``reference_allowances`` is set.
        reference_allowances: Use the named allowances' reference-date table
            values, prorated by the paid fraction of the tabular salary.
        whole_pay: Whether the base is the whole monthly pay, the seniority
            and the individual elements included (Terme art. 69 V: "non potrà
            essere inferiore all'1% della retribuzione globale di fatto"), in
            place of the base salary; ``allowances`` is then empty.
        paid_gross: Use earnings actually paid, less unpaid absences.
        requires_pay: Do not withhold or carry dues when gross pay is zero.
        level_bases: Dated tabular dues bases when the payroll table bundles
            other components. Use the same paid fraction as the salary.
        seniority: Include paid seniority increments in the table base.
        floor: A stated amount may raise but not lower the calculated dues.
        role_excluded_allowance: A named allowance omitted for excluded roles.
        excluded_roles: Roles that omit ``role_excluded_allowance``.
        inps_rates: Rates on the contribution base by declared subsector.
        provenance: Source of the clause, when no ``rate`` carries it.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: TimeSeries | None = None
    reference: UnionDuesReference = UnionDuesReference.MONTH
    payments: Literal[12, 13, 14] = 12
    allowances: tuple[str, ...] = ()
    reference_allowances: bool = False
    whole_pay: bool = False
    paid_gross: bool = False
    requires_pay: bool = False
    level_bases: dict[str, TimeSeries] = {}
    seniority: bool = False
    floor: bool = False
    role_excluded_allowance: str | None = None
    excluded_roles: frozenset[str] = frozenset()
    inps_rates: dict[str, TimeSeries] = {}
    provenance: RuleProvenance | None = None
