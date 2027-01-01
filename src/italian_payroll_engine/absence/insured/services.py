"""The terms a run pays a maternity leave or a work injury with."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.clause.rules import (
    injury_by_category,
    injury_sundays,
    of_section,
)
from italian_payroll_engine.absence.insured.insurer.services import injury_rates
from italian_payroll_engine.absence.insured.models import InjuryRates
from italian_payroll_engine.absence.insured.public.rules import public_payer
from italian_payroll_engine.absence.insured.qualified.services import qualified_pay
from italian_payroll_engine.absence.insured.reference.services import (
    february_pay,
    minimum_moved,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.term.rules import hourly_percentages
from italian_payroll_engine.absence.insured.weather.services import weather_terms
from italian_payroll_engine.compensation.hourly.absence.rules import (
    absence_terms,
    contract_week,
)
from italian_payroll_engine.employment.full_time.rules import (
    is_vertical,
    part_time_ratio,
)
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.seasonal.rules import paid_by_inps, payer_notice
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.variable_pay.reflection.services import (
    run_pay_share,
    run_shift_average,
    suspension_share,
)
from italian_payroll_engine.variable_pay.tfr.rules import piecework_in_tfr

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.absence.insured.models import (
        InsuredAbsenceRates,
        InsuredAbsenceRules,
    )
    from italian_payroll_engine.absence.insured.parental.hourly.models import (
        ParentalHourlyClause,
    )
    from italian_payroll_engine.absence.insured.public.rules import PublicPayer
    from italian_payroll_engine.absence.insured.weather.services import WeatherTerms
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.agreement.types import TaxSector
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.hourly.absence.rules import AbsenceTerms
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.seniority.inputs import SeniorityFact
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["InsuredTerms", "insured_terms"]

#: Full-time weekly hours when neither the employment nor the CCNL states them.
_DEFAULT_WEEKLY_HOURS = Decimal(40)
_MONTHS = 12


@dataclass(frozen=True)
class InsuredTerms:
    """Rules and facts of the run for the absences an insurer pays.

    Attributes:
        employed: Employed days of the month whose monthly pay the run
            posts; ``None`` when it posts none.
        pay: The pay of the month, ``None`` without a CCNL daily quota.
        rates: The statutory indemnities.
        rules: The CCNL treatment, ``None`` when the CCNL states none.
        hourly_divisor: CCNL monthly hours, for the INAIL daily base.
        weekly_hours: Full-time weekly hours, for the INAIL daily base: those
            stated, else those of the CCNL divisor.
        permanent: Whether the contract is permanent.
        apprentice: Whether the contract is an apprenticeship.
        period: The employment, with its hire and its probation, when stated.
        rule: Identifier of the CCNL rule.
        rule_version: Version of the CCNL ruleset.
        source: Location of the CCNL rule, if recorded: the maternity
            clause, else the injury clause.
        injury_source: Location of the CCNL injury clause, if recorded.
        category: Category of the worker, which selects the maternity base.
        monthly_payments: Monthly payments a year of the CCNL, by date.
        vertical: Whether it is a vertical or mixed part time (``work_pattern``).
        weekday_hours: Optional schedule for daily parental leave.
        hourly_clause: The CCNL rule on the parental leave by the hour,
            ``None`` when the bundle does not record one.
        part_time: Part-time ratio of the worker, ``None`` full time.
        week: Hours by weekday of a worker paid the hours of the calendar, which
            leave out every absence: none deducts anything; else ``None``.
        paid_by_the_hour: Whether the run pays the worker by the hour
            worked: the absent hours are not among them, so the days
            deduct nothing from the pay.
        seniority: Recognised seniority, for a top-up by seniority band;
            ``None`` when not known.
        absence: The percentages the sick and injury hours of a worker
            paid by the hour earn; ``None`` when none applies.
        hourly_chain: Full-time pay chain of a month, before the hours.
        contract_hours: Contracted weekly hours the worker states.
        week_days: Working days of the full-time week, ``None`` when not stated.
        seasonal_direct: Whether INPS pays a seasonal worker directly, the
            top-up of the CCNL staying with the employer; ``None`` unknown.
        sunday_holidays: Holidays on a Sunday the injury clause pays to a
            worker who rests on another day (:func:`injury_sundays`).
        weather: What a weather stop is paid with, ``None`` without the clause.
        injury_by_category: Whether the CCNL pays an injury by category.
        sector: INPS sector the run reads for the employer.
        shift_average: Monthly average shift premium in the injury and maternity.
        public: A public administration, which pays the leaves itself.
        percentages: Sum of the CCNL percentages on the hours, if any.
        february_pay: Contractual pay of 1 February, if known (:mod:`.reference`).
        minimum_moved: Whether the month before had another minimo.
        qualified: Pay an apprentice's injury is measured on (:mod:`.qualified`).
    """

    employed: tuple[date, date] | None
    pay: MonthPay | None
    rates: InsuredAbsenceRates
    rules: InsuredAbsenceRules | None
    hourly_divisor: Decimal
    weekly_hours: Decimal
    permanent: bool
    rule: str
    rule_version: str
    source: SourceLocation | None = None
    injury_source: SourceLocation | None = None
    category: WorkerCategory | None = None
    monthly_payments: TimeSeries | None = None
    vertical: bool = False
    weekday_hours: tuple[Decimal, ...] | None = None
    employer: EmployerProfile | None = None
    apprentice: bool = False
    period: EmploymentPeriod | None = None
    hourly_clause: ParentalHourlyClause | None = None
    part_time: Decimal | None = None
    paid_by_the_hour: bool = False
    week: Mapping[int, Decimal] | None = None
    absence: AbsenceTerms | None = None
    seniority: SeniorityFact | None = None
    hourly_chain: MonthlyPayChain | None = None
    contract_hours: Decimal | None = None
    week_days: int | None = None
    seasonal_direct: bool | None = False
    sunday_holidays: frozenset[date] = frozenset()
    weather: WeatherTerms | None = None
    injury_by_category: bool = False
    sector: TaxSector | None = None
    shift_average: Decimal = Decimal(0)
    public: PublicPayer | None = None
    qualified: MonthPay | None = None
    percentages: Decimal | None = None
    february_pay: Decimal | None = None
    minimum_moved: bool = False

    @property
    def injury_rates(self) -> InjuryRates:
        """Use the agreement's insurer bands, else the unchanged INAIL law."""
        clause = None if self.rules is None else self.rules.injury
        return injury_rates(self.rates.injury, clause)

    @property
    def inps_advanced(self) -> bool:
        """Whether the employer advances the INPS indemnities of the leaves."""
        return not (self.inps_direct or self.seasonal_direct is True)

    def advance(self, indemnity: Decimal) -> Decimal:
        """Return the part of ``indemnity`` the employer advances.

        D.Lgs. 151/2001 artt. 22 c. 2, 29 and 34 c. 4 pay the indemnities of
        the maternity, paternity and parental leave as D.L. 663/1979 art. 1
        says; D.Lgs. 80/2015 art. 24 c. 4 that of gender violence as maternity.

        Returns:
            All of it, or zero when INPS pays the worker directly.
        """
        return indemnity if self.inps_advanced else Decimal(0)

    def payer(self, capability: str) -> tuple[CalculationIssue, ...]:
        """Return the notice of a seasonal contract whose payer is not known.

        Returns:
            The notice of :func:`.payer_notice` for ``capability``.
        """
        advanced = None if self.rules is None else self.rules.seasonal_advanced
        return payer_notice(self.seasonal_direct, advanced, capability)

    @property
    def inps_direct(self) -> bool:
        """Whether INPS pays the indemnities of the leaves to the worker itself."""
        return self.rules is not None and self.rules.inps_pays_directly is not None


def _normal_week(ctx: RunContext, work: CCNLWorkRules | None) -> Decimal:
    """Return the weekly hours the INAIL daily base takes.

    The divisor of the CCNL is of its own week (Calzaturiero: 169 for 39
    hours): a week of 40 hours over it would raise the indemnity.

    Returns:
        The full-time week stated, else that of the CCNL divisor, else the
        normal week of the CCNL (Logistica art. 9: 39 hours), else 40.
    """
    stated = ctx.request.full_time_weekly_hours
    if stated is not None:
        return Decimal(stated.value)
    supplements = None if work is None else work.time_supplements
    if supplements is None:
        return _DEFAULT_WEEKLY_HOURS
    week = supplements.hourly_divisor_weekly_hours
    if week is None and supplements.normal_week is not None:
        week = supplements.normal_week.hours_at(
            ctx.request.level_code, ctx.contract.tctx.competence
        )
    return _DEFAULT_WEEKLY_HOURS if week is None else week


def _injury_rules(
    ctx: RunContext, work: CCNLWorkRules | None
) -> InsuredAbsenceRules | None:
    """Select the injury rule for the worker's role.

    Returns:
        The insured absence rules, with the matching role's injury clause.

    Raises:
        InvalidInputError: More than one injury role applies.
    """
    rules = of_section(
        None if work is None else work.insured_absence, ctx.request.employer
    )
    if work is not None and rules is not None:
        role_rules = work.injury_rules_by_role
        term_rules = work.fixed_term_injury_rules_by_role
        if term_rules and not isinstance(
            ctx.request.contract_type, (Permanent, Apprentice)
        ):
            role_rules = {**role_rules, **term_rules}
        matched = [
            role_rules[role] for role in (ctx.request.roles or ()) if role in role_rules
        ]
        if len(matched) > 1:
            msg = "more than one injury role applies"
            raise InvalidInputError(
                msg, field="Employment.roles", feature="workplace_injury"
            )
        if matched:
            rules = rules.model_copy(update={"injury": matched[0]})
    return rules


def _insured_pay(
    ctx: RunContext, sick: SicknessTerms, ccnl: CCNL, competence: date
) -> MonthPay | None:
    """Build the monthly insured-pay basis when a quota is available.

    Returns:
        The monthly pay basis, or ``None`` without a quota or chain.
    """
    if sick.quota is None or sick.chain is None:
        return None
    months = ccnl.parameters.additional_months.value_at(competence)
    return MonthPay(
        chain=sick.chain,
        quota=sick.quota,
        extra_months=months - _MONTHS,
        employee_rate=sick.employee_rate,
        agreed_share=run_pay_share(ctx),
        tfr_share=suspension_share(ctx),
        piecework=sick.piecework,
        piecework_in_tfr=piecework_in_tfr(ccnl),
    )


def insured_terms(ctx: RunContext) -> InsuredTerms:
    """Return the terms of the run for the absences an insurer pays.

    Returns:
        The terms; without a CCNL daily quota their pay is ``None`` and an
        absence posts nothing.  An employer of the legacy section takes the
        injury rules of its section, when the CCNL sets them apart.
    """
    sick = sickness_terms(ctx)
    ccnl = ctx.contract.ccnl
    competence = ctx.contract.tctx.competence
    work = ccnl.work_rules
    rules = _injury_rules(ctx, work)
    pay = _insured_pay(ctx, sick, ccnl, competence)
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    record = None
    if rules is not None:
        clause = rules.maternity or rules.injury
        record = None if clause is None else clause.provenance.location
    return InsuredTerms(
        employed=sick.employed,
        pay=pay,
        rates=ctx.repo.load_insured_absence_rates(),
        rules=rules,
        hourly_divisor=ccnl.parameters.hourly_divisor.value_at(competence),
        weekly_hours=_normal_week(ctx, work),
        permanent=isinstance(ctx.request.contract_type, Permanent),
        seasonal_direct=paid_by_inps(
            ctx.request.contract_type,
            None if rules is None else rules.seasonal_advanced,
        ),
        apprentice=isinstance(ctx.request.contract_type, Apprentice),
        period=ctx.request.employment_period,
        hourly_clause=None if work is None else work.parental_hourly,
        part_time=part_time_ratio(ctx.request),
        rule=f"{name}:work_rules.insured_absence",
        rule_version=(
            str(competence.year) if ccnl.ruleset is None else ccnl.ruleset.version
        ),
        source=record,
        injury_source=(
            None
            if rules is None or rules.injury is None
            else rules.injury.provenance.location
        ),
        category=sick.category,
        injury_by_category=injury_by_category(work),
        sector=ccnl.meta.tax_sector,
        public=public_payer(ctx),
        monthly_payments=sick.monthly_payments,
        vertical=is_vertical(ctx.request.work_pattern, ctx.request.full_time_week_days),
        weekday_hours=(
            ctx.request.work_pattern.weekday_hours
            if ctx.request.work_pattern is not None
            and is_vertical(ctx.request.work_pattern, ctx.request.full_time_week_days)
            else None
        ),
        employer=ctx.request.employer,
        paid_by_the_hour=sick.paid_by_the_hour,
        week=None if ctx.proration.hourly is None else ctx.proration.hourly.of_week,
        absence=absence_terms(ctx),
        seniority=ctx.request.seniority,
        hourly_chain=ctx.full_time_chain,
        week_days=ctx.request.full_time_week_days,
        contract_hours=contract_week(ctx),
        sunday_holidays=injury_sundays(ctx, rules),
        shift_average=run_shift_average(ctx),
        weather=weather_terms(ctx),
        qualified=qualified_pay(ctx, pay),
        percentages=hourly_percentages(ccnl, competence),
        february_pay=february_pay(ctx),
        minimum_moved=minimum_moved(ctx),
    )
