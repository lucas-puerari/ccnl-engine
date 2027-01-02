"""The rules a CCNL keeps for the workers hired by a day.

Commercio, protocol 2 of the agenzie di scommesse, arts. 5, 6 and 9: the
workers hired before 1 January 2000 keep the biennial increments of the CCNL
Agenzie Ippiche of 1996 and ten months of sickness at full pay, and thirty
days of ferie when they already had them ("che già usufruivano").  Allegato
4: in the provinces of Trieste and Gorizia the workers in service on 1
October 1976 have the INPS sickness indemnity topped up to 100% of the pay.
Unionchimica art. 21: the quadri, impiegati and qualifiche speciali hired by
31 July 1990 have two more days of ferie.  Lavanderie industriali art. 45: the
renewal of 19 May 2026 sets new periods for the apprentices to A2 from 1
January 2026, and who was hired before keeps those of 2023.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.apprenticeship.models import ApprenticeshipTrack
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.severance.base.models import CohortTfrBase
from italian_payroll_engine.sickness.integration.models import SicknessRules

__all__ = ["HireCohort"]


class HireCohort(BaseModel):
    """Rules that replace the CCNL's for the workers hired by a day.

    A worker is in the cohort when hired on or before ``hired_until``
    (``EmploymentPeriod.started_on``, else the start of the
    ``SeniorityFact``), the employer is of one of ``subsectors``
    (``EmployerProfile.subsector``), or of the legacy section when
    ``legacy_section`` is set, the worker is of one of ``categories``
    and works in one of ``provinces`` (``PeriodFacts.work_province``); an
    empty tuple sets no condition.  The first cohort of the CCNL the worker is
    in applies.

    Attributes:
        hired_until: Last hire day of the cohort, inclusive.
        subsectors: Sub-sectors of the employer the cohort is limited to.
        legacy_section: Whether the cohort is only of the employers of the
            legacy section (``EmployerProfile.legacy_section_applicable``;
            Logistica art. 24, norma transitoria "per i magazzini generali").
        provinces: ISO 3166-2:IT work provinces the cohort is limited to.
        categories: Worker categories the cohort is limited to; the category
            is the stated one, else the one of the level.
        seniority_increments: Increments in place of the CCNL's, ``None``
            to keep them.
        sickness_rules: Sickness rules in place of the CCNL's, ``None`` to
            keep them.
        annual_leave_days: Days of ferie a year in place of the CCNL's,
            ``None`` to keep them.
        annual_leave_days_by_week: Replacement days for a stated full-time
            working week of five or six days; absent days keep the general value.
        annual_leave_role: Role of ``Employment.roles`` that states the
            worker holds those days, ``None`` when the whole cohort does.
        permits_out: Permit buckets the cohort does not accrue, because it
            keeps another treatment in their place (Servizi ambientali,
            Appendix A art. 21: the abolished holidays of the staff in service
            on 30 April 2008).
        apprenticeship: Tracks in place of the CCNL's for the destination
            levels they cover, empty to keep them.
        tfr_base: List of the TFR base in place of the CCNL's, ``None`` to
            keep it (Servizi ambientali, Appendix A art. 71).
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hired_until: date
    subsectors: tuple[str, ...] = ()
    legacy_section: bool = False
    provinces: tuple[str, ...] = ()
    categories: tuple[WorkerCategory, ...] = ()
    seniority_increments: SeniorityIncrements | None = None
    sickness_rules: SicknessRules | None = None
    annual_leave_days: Decimal | None = Field(default=None, gt=0)
    annual_leave_days_by_week: dict[int, Annotated[Decimal, Field(gt=0)]] = Field(
        default_factory=dict
    )
    annual_leave_role: str | None = Field(default=None, min_length=1)
    permits_out: tuple[LeaveBucket, ...] = ()
    apprenticeship: tuple[ApprenticeshipTrack, ...] = ()
    tfr_base: CohortTfrBase | None = None
    provenance: RuleProvenance

    def holds(
        self,
        hired_on: date | None,
        subsector: str | None,
        province: str | None,
        category: WorkerCategory | None = None,
        *,
        legacy_section: bool | None = None,
    ) -> bool | None:
        """Return whether a worker is in the cohort.

        Returns:
            ``False`` when a stated fact rules the worker out, ``None`` when
            no stated fact does and one of the hire date and a needed
            province is not stated, else ``True``.  An unstated sub-sector
            or section is the main one of the CCNL, outside such a cohort;
            a cohort of provinces with neither the hire date nor the
            province stated holds no worker, nor does one of categories a
            worker whose category neither the caller nor the level states.
        """
        if self.categories and category not in self.categories:
            return False
        if self._other_employer(subsector, province, legacy_section=legacy_section):
            return False
        if hired_on is not None and hired_on > self.hired_until:
            return False
        unplaced = bool(self.provinces) and province is None
        if hired_on is None and unplaced:
            return False
        if hired_on is None or unplaced:
            return None
        return True

    def _other_employer(
        self,
        subsector: str | None,
        province: str | None,
        *,
        legacy_section: bool | None,
    ) -> bool:
        """Return whether a fact of the employer rules the worker out.

        Returns:
            ``True`` for another sub-sector or section than those of the
            cohort, or a stated province out of its own.
        """
        if self.subsectors and subsector not in self.subsectors:
            return True
        if self.legacy_section and not legacy_section:
            return True
        elsewhere = province is not None and province not in self.provinces
        return bool(self.provinces) and elsewhere
