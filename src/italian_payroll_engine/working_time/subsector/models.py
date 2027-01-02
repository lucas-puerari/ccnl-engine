"""Rules a CCNL sets apart for the employers of a sub-sector.

Pubblici esercizi FIPE, special parts of the stabilimenti balneari (artt.
245, 250) and of the alberghi diurni (art. 266): their own sickness
supplement and, for the balneari non impiegati, a 44-hour week paid over
190 hours.  Vetro chapter XVII: the lampade e display have their own
overtime, night and holiday premiums in place of the general art. 19.
"""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.insured.injury.models import InjuryRules
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.models import AbsenceRules
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.accrual_rule.models import (
    ExtraMonthAccrualRule,
)
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.entry.models import EntryPay
from italian_payroll_engine.compensation.fourteenth.models import (
    FourteenthHours,
    HeadcountMonths,
)
from italian_payroll_engine.compensation.hardship.models import HardshipAllowances
from italian_payroll_engine.compensation.holiday_bonus.models import HolidayBonus
from italian_payroll_engine.compensation.home_work.models import HomeWorkRules
from italian_payroll_engine.compensation.probation_exit.models import ProbationExitPay
from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.leave.flexibility.models import FlexibilityPermits
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.personal_withholding.fine.models import FineCap
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.seniority.definitions.models import PromotionRepricing
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.short.models import ShortSicknessDeductions
from italian_payroll_engine.termination.notice.models import NoticeRules
from italian_payroll_engine.variable_pay.commission.models import (
    CommissionGuarantee,
    CommissionPay,
)
from italian_payroll_engine.variable_pay.crew.models import CrewCover
from italian_payroll_engine.working_time.models import TimeSupplements
from italian_payroll_engine.working_time.standby.models import StandbyRules
from italian_payroll_engine.working_time.tfr.models import SupplementTfrRule
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

__all__ = ["SubsectorRules"]


class SubsectorRules(BaseModel):
    """The rules of a sub-sector that replace the CCNL's.

    Attributes:
        home_work: Home worker tariffs of this sub-sector alone.
        sickness_rules: Sickness rules of the sub-sector, ``None`` to keep
            the CCNL's.
        short_absence_deductions: Deductions on the short sickness events of
            the sub-sector, in the CCNL's sickness rules (Servizi ambientali,
            Appendix B p. 200: the firms of the CCNL of 6 December 2016).
        sickness_rules_by_category: Sickness rules of the workers of a
            category in the sub-sector, in place of the CCNL's by category
            (Legno-lapidei artigianato art. 49: operai and impiegati of the
            lapidei apart from those of the legno); empty to keep them.
        injury_rules_by_category: Injury rules of the workers of a category in
            the sub-sector, in place of the CCNL's by category (Tessile-moda
            artigianato art. 118: the impiegati of the occhialeria to the
            recovery); empty to keep them.
        injury_rules: Injury rules of every worker of the sub-sector, in
            place of the CCNL's and of its legacy section's.
        maternity: The maternity top-up of the sub-sector, in place of the
            CCNL's (Tessile-moda artigianato art. 65: the ceramica with a limit on
            the absence after the birth, the chimica for the whole leave).
        hourly_divisor_by_category: Hourly divisor of the workers of a
            category, in place of the CCNL's.
        sunday_holidays: The holidays the sub-sector pays on a Sunday, in
            place of the CCNL's (operai florovivaisti art. 42).
        travel_allowance: The trasferta of the sub-sector, in place of the
            CCNL's (Legno-lapidei artigianato art. 48 bis: the lapidei).
        time_supplements: The overtime and supplement bands and the hourly
            base of the sub-sector, in place of the CCNL's (Vetro chapter
            XVII: art. 19 of the lampade e display replaces the general one).
        absence_rules_by_category: The daily quota of an absence of the
            workers of a category, in place of the CCNL's (Vetro art. 28:
            the lampade e display quadri and impiegati divide by 25).
        notice: The notice of the employers of the sub-sector, in place of
            the CCNL's (Servizi ambientali art. 69 c. 4: the companies that
            applied the CCNL of 10 July 2016 keep its notice).
        additional_months: The monthly payments of the sub-sector, in place
            of the CCNL's (Chimica, Lubrificanti e GPL art. 52: a
            quattordicesima at the end of June).
        additional_months_by_headcount: The same by the employees of the
            employer, from the smallest size (Alimentari, oil and margarine point
            19: 35% and 50% of a quattordicesima up to 10 and 40); empty for
            every size.
        fourteenth_hours: The quattordicesima of more hours than a month
            (Alimentari, sugar point 16: 226 hours).
        section_role: The role (``Employment.roles``) that names the sub-sector
            too (Alimentari: ``oil_industry``): refused without it.
        accrual_rule: When a fraction of a month is a rateo of its extra months,
            in place of the CCNL's (Chimica, Lubrificanti e GPL art. 17: "pari o
            superiori a 15 giorni").
        standby_rules: The reperibilità of the sub-sector, in place of the
            CCNL's (Commercio, sosta e parcheggi protocol art. 2: the only
            standby of the CCNL).
        leave_flexibility: The permits a programme of flexibility adds in
            the sub-sector, in place of the CCNL's (Commercio, agenti
            immobiliari FIMAA protocol art. 5: 45 minutes a week up to 44
            hours, 70 up to 48).
        entry_pay: The entry pay of the sub-sector, in place of the CCNL's
            (Logistica, craft section Art. 5: 85% of the minimo in the first
            year of a hire over 29).
        other_entry_pay: A second entry pay clause of the sub-sector, beside
            the CCNL's, which the caller names (Logistica, a driver of a
            craft firm); ``None`` when it has none.
        crew_cover: The pay of an absent member the crew shares in the
            sub-sector (Federmeccanica, steel plants, art. 9).
        monthly_extra_months: The clause that lets the employers of the
            sub-sector pay the 13th and 14th ratei with each month, by written
            consent (Logistica, craft section art. 8).
        accrual_by_hour: The clause that matures the 13th, the 14th, the ferie
            and the permits on the hours of the month (Logistica, cooperative
            section art. 61).
        allowances_by_level: The fixed allowances of a level, every one the
            sub-sector pays, in place of the level's; a level left out keeps
            its own (Chimica, Abrasivi arts. 15 and 50: another elemento
            perequativo, the EAR of the quadri of category A alone).
        holiday_bonus: The yearly bonus of the sub-sector, in place of the
            CCNL's (Chimica, Abrasivi p. 220: 22% of the TEM in July).
        leave_rules: The ferie and the permits of the sub-sector, in place of
            the CCNL's, those by level and by category included (Chimica
            art. 13, Lubrificanti e GPL: 20, 23 and 27 days).
        leave_rules_by_category: The leave rules of a category in the
            sub-sector, beside ``leave_rules`` (Chimica affini PMI, annex 8 of
            2006: the operai of the tanneries).
        supplement_tfr: What enters the TFR base in the sub-sector, in place of
            the CCNL's (the same, annex 12: no increase of merit).
        commission_pay: The institutes that hold the average commissions in
            the sub-sector alone (Industria turistica arts. 193, 210 and 211:
            the travel firms).
        commission_guarantee: The monthly minimum of the staff paid by
            commission in the sub-sector alone (Industria turistica art. 204).
        fine_caps: The caps of the disciplinary fines of the sub-sector, in place
            of the CCNL's (operai florovivaisti art. 79: half a day); empty to
            keep them.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    # Stone art. 45 bis reprices old steps on promotion; wood art. 45 keeps them.
    seniority_on_promotion: PromotionRepricing | None = None
    home_work: HomeWorkRules | None = None
    hardship: HardshipAllowances | None = None
    sickness_rules: SicknessRules | None = None
    short_absence_deductions: ShortSicknessDeductions | None = None
    sickness_rules_by_category: dict[WorkerCategory, SicknessRules] = Field(
        default_factory=dict
    )
    apprentice_sickness_rules_by_category: dict[WorkerCategory, SicknessRules] = Field(
        default_factory=dict
    )
    injury_rules_by_category: dict[WorkerCategory, InjuryRules] = Field(
        default_factory=dict
    )
    injury_rules: InjuryRules | None = None
    maternity: MaternityRules | None = None
    hourly_divisor_by_category: dict[WorkerCategory, TimeSeries] = Field(
        default_factory=dict
    )
    sunday_holidays: SundayHolidayPay | None = None
    travel_allowance: CcnlTravelAllowance | None = None
    time_supplements: TimeSupplements | None = None
    absence_rules_by_category: dict[WorkerCategory, AbsenceRules] = Field(
        default_factory=dict
    )
    notice: NoticeRules | None = None
    probation_exit: ProbationExitPay | None = None
    additional_months: TimeSeries | None = None
    additional_months_by_headcount: tuple[HeadcountMonths, ...] = ()
    fourteenth_hours: FourteenthHours | None = None
    section_role: str | None = None
    accrual_rule: ExtraMonthAccrualRule | None = None
    standby_rules: StandbyRules | None = None
    leave_flexibility: FlexibilityPermits | None = None
    entry_pay: EntryPay | None = None
    other_entry_pay: EntryPay | None = None
    crew_cover: CrewCover | None = None
    monthly_extra_months: RuleProvenance | None = None
    accrual_by_hour: RuleProvenance | None = None
    commission_pay: CommissionPay | None = None
    commission_guarantee: CommissionGuarantee | None = None
    allowances_by_level: dict[str, tuple[Allowance, ...]] = Field(default_factory=dict)
    holiday_bonus: HolidayBonus | None = None
    leave_rules: LeaveRules | None = None
    leave_rules_by_category: dict[WorkerCategory, LeaveRules] = Field(
        default_factory=dict
    )
    supplement_tfr: SupplementTfrRule | None = None
    fine_caps: tuple[FineCap, ...] = ()

    @model_validator(mode="after")
    def _leave_of_any_week(self) -> Self:
        own = (self.leave_rules, *self.leave_rules_by_category.values())
        if any(
            leave is not None
            and (leave.week_days_annual_days or leave.rota_annual_days)
            for leave in own
        ):
            msg = "the leave rules of a sub-sector do not vary with the working week"
            raise ValueError(msg)
        if self.leave_rules_by_category and self.leave_rules is None:
            msg = "the leave rules by category need those of the others"
            raise ValueError(msg)
        return self

    def entry_pay_beside(self, general: EntryPay | None) -> EntryPay | None:
        """Return the entry pay of the sub-sector on a CCNL that pays ``general``.

        Returns:
            :attr:`entry_pay`, else ``general`` with :attr:`other_entry_pay`
            as its alternative.
        """
        if self.entry_pay is not None or general is None:
            return self.entry_pay
        return general.model_copy(update={"alternative": self.other_entry_pay})
