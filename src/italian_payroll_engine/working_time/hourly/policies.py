"""Hourly base of a CCNL: the monthly pay elements over its hourly divisor.

The rate an overtime hour, a supplement or an absence is paid with is, when
the caller does not state it, the hourly base of the CCNL: the monthly pay
elements its ``work_rules.time_supplements.hourly_base_method`` names,
divided by the worker's level-specific ``hourly_divisor`` when present, or
``parameters.hourly_divisor`` otherwise, in force on the day of the event.
A sourced level ``hourly_base_method`` can also select different pay elements.
The elements are those of the worker's level, seniority and allowances on
a full-time month (the CCNL divisor is a full-time divisor), reduced by the
apprenticeship percentage of an apprentice.

The engine derives it only from a sourced rule, never from a default:

- the CCNL or level ``hourly_base_provenance`` is ``verified``;
- a divisor is in force on the day;
- the full-time week of the employment, when stated, is the one the divisor
  belongs to (``hourly_divisor_weekly_hours``), after ``week_divisors`` swapped
  in its own (Turismo art. 151: 190 for 44 hours, not 172).

A sourced sub-sector hourly minimum instead supplies a direct hourly floor:
it is never derived by dividing another sub-sector's monthly wage. A date
without a sourced hourly floor requires the caller's contractual hourly rate.

Otherwise the event needs the caller's value and the run is rejected with
:class:`~italian_payroll_engine.errors.MissingRuleError` naming the reason.

The individual elements of the worker (``Employment.individual_elements``:
superminimi, aumenti di merito, assegni ad personam) enter the base as the
CCNL ``time_supplements.individual_elements`` rule says: in the hour and in
its supplements, in neither, or in the hour only (Commercio art. 149: the
hour at the retribuzione di fatto, the maggiorazione on the normale
retribuzione).  A rule that lists their ``codes`` leaves the others out of the
hourly base of the CCNL (Comparto Sanità art. 59 c. 2 b: the differenziali
economici alone).  A band whose own base is the paga base, with the contingenza
at most, never counts them.  A worker with individual elements under a CCNL
whose rule is neither ``verified`` nor ``derived`` has no derived base.  Every
derived decision reports ``individual_elements``: ``included``,
``not_included`` or ``none``.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.variable_pay.piecework.rules import piecework_in_premiums
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.components.rules import (
    base_record,
    components,
    individual,
    level_method,
    named_individual,
    rateo,
    ruled_individual,
    week_mismatch,
    with_hourly_rates,
)
from italian_payroll_engine.working_time.hourly.validators import reject_underived
from italian_payroll_engine.working_time.supplement.models import (
    HourlyBaseMethod,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.absence.month.models import MonthDeduction
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.working_time.category.models import CategoryPremiums
    from italian_payroll_engine.working_time.models import TimeSupplements

__all__ = ["BASE_PATH", "PIECEWORK", "HourlyBase", "HourlyTerms"]

#: A rule read from a clause, by its words or by a declared reading of them.
_SOURCED = frozenset({ProvenanceStatus.VERIFIED, ProvenanceStatus.DERIVED})
#: Element of a premium base that is the minimum profit of a pieceworker.
PIECEWORK = "piecework_minimum"
#: Path of the hourly base method in a CCNL file.
BASE_PATH = "work_rules.time_supplements.hourly_base_method"


@dataclass(frozen=True)
class HourlyTerms:
    """What the hourly base of a run's worker is derived from; by default nothing.

    Attributes:
        ccnl: The CCNL of the run.
        chain: Full-time pay chain of the worker on the competence date.
        pay_chain: Pay chain of the run, at the worker's hours.
        month_chain: The same of a whole month, however many days are employed.
        level_code: Level of the worker, selecting the bands of a level.
        roles: Roles of the worker; ``None`` when not stated.
        category: Worker category for a category-specific fine ceiling.
        full_time_weekly_hours: Full-time week, when stated.
        tfs: Whether the worker is under the TFS, without a TFR.
        part_time, apprentice: Whether the employment is one.
        day_share: Weekly hours of a part-timer over the full-time ones, else 1.
        hours_changes: The same from each day the hours change on, if they do.
        pattern: Hours of each weekday and months worked, when stated.
        vertical: Whether they are of a vertical or mixed part time, whose day
            is not one of the days of the full-time month.
        work_province: ISO 3166-2:IT province of work, when stated.
        ruleset, version: Ruleset identifier of the CCNL, and its version.
        by_category: The premiums of each category, when it is not known.
        commission: Average commissions in the retribuzione di fatto.
        full_time_week_days: Days of the full-time week, when stated.
        employed: First and last employed day of the month of the run.
        deduction: What the absence being paid deducts, when the month of
            the run settles it (:mod:`~italian_payroll_engine.absence.month.services`).
        holiday_paid: Whether the month pays a holiday quota of its own.
        absences: The unpaid absences of the run without the caller's rate.
        schedule_covered: A short employment span earns the full monthly pay.
        turn_hours_share: Hours share of a worked day for prorated turn allowances.
        patron_saint_day: Local holiday of the employer as ``MM-DD``, when stated.
        sunday_is_rest_day: Whether Sunday is the weekly rest day.
    """

    ccnl: CCNL | None = None
    chain: MonthlyPayChain | None = None
    pay_chain: MonthlyPayChain | None = None
    month_chain: MonthlyPayChain | None = None
    level_code: str | None = None
    roles: frozenset[str] | None = None
    category: WorkerCategory | None = None
    full_time_weekly_hours: Decimal | None = None
    part_time: bool = False
    vertical: bool = False
    day_share: Decimal = Decimal(1)
    hours_changes: tuple[tuple[date, Decimal], ...] = ()
    pattern: WorkPattern | None = None
    apprentice: bool = False
    work_province: str | None = None
    ruleset: str = "ccnl"
    version: str = "none"
    by_category: tuple[CategoryPremiums, ...] = ()
    tfs: bool = False
    commission: Decimal = Decimal(0)
    full_time_week_days: int | None = None
    employed: tuple[date, date] | None = None
    deduction: MonthDeduction | None = None
    holiday_paid: bool = False
    absences: tuple[AbsenceEvent, ...] = ()
    schedule_covered: bool = False
    turn_hours_share: Decimal = Decimal(1)
    patron_saint_day: str | None = None
    sunday_is_rest_day: bool = True

    @property
    def supplements(self) -> TimeSupplements | None:
        """The time-supplement rules of the CCNL, ``None`` without them."""
        rules = None if self.ccnl is None else self.ccnl.work_rules
        return None if rules is None else rules.time_supplements

    @property
    def level(self) -> Level | None:
        """The worker's level, if the contract and code are known.

        Returns:
            The matching level, or ``None`` without it.
        """
        if self.ccnl is None:
            return None
        return next((lv for lv in self.ccnl.levels if lv.code == self.level_code), None)

    @property
    def base_source(self) -> SourceLocation | None:
        """Location of the hourly base rule, when recorded."""
        supplements = self.supplements
        level = self.level
        record = base_record(supplements, level)
        return None if record is None else record.location

    def rule_of(self, path: str) -> str:
        """Return the rule identifier of ``path`` in the CCNL.

        Returns:
            ``<ruleset>:<path>``.
        """
        return f"{self.ruleset}:{path}"

    def _parts(
        self, day: date
    ) -> tuple[CCNL, MonthlyPayChain, TimeSupplements, Decimal] | str:
        """Return what the hourly base on ``day`` is built from, or why not.

        Returns:
            The CCNL, the chain, the supplement rules and the divisor, or the
            reason the base cannot be derived.
        """
        supplements = self.supplements
        record = None if supplements is None else supplements.hourly_base_provenance
        level = self.level
        if level is not None and level.hourly_base_provenance is not None:
            record = level.hourly_base_provenance
        if (
            self.ccnl is None
            or self.chain is None
            or supplements is None
            or record is None
            or record.status is not ProvenanceStatus.VERIFIED
        ):
            return f"the CCNL ({self.ruleset}) has no verified hourly base"
        week = supplements.hourly_divisor_weekly_hours
        stated = self.full_time_weekly_hours
        if week_mismatch(level, week, stated):
            return (
                f"the CCNL ({self.ruleset}) hourly divisor is the one of a "
                f"{week}-hour week and the employment states a full-time week "
                f"of {stated} hours, whose divisor is not modelled"
            )
        series = (
            level.hourly_divisor
            if level is not None and level.hourly_divisor is not None
            else self.ccnl.parameters.hourly_divisor
        )
        period = series.period_at(day)
        if period is None or period.value is None:
            return f"the CCNL ({self.ruleset}) has no hourly divisor on {day}"
        return self.ccnl, self.chain, supplements, period.value

    def base(
        self,
        day: date,
        field: str | None,
        feature: str,
        method: HourlyBaseMethod | None = None,
        *,
        excluded: tuple[str, ...] | None = None,
        individual_codes: tuple[str, ...] | None = None,
        rateo_excluded: tuple[str, ...] = (),
        supplement: bool = False,
        overtime: bool = False,
    ) -> HourlyBase:
        """Return the hourly base on ``day``.

        Args:
            day: Day of the event; the divisor in force on it applies.
            field: Unstated caller field the base stands in for, or ``None``
                when the event requires the agreement's own base.
            feature: Capability of the event, named in the error.
            method: Elements of a band with its own base; ``None`` for the
                hourly base of the CCNL.  A band on the paga base, with or
                without the contingenza, leaves the individual elements out.
            excluded: Allowances a band leaves out of its own base; ``None``
                for those of the CCNL.
            individual_codes: Individual elements named by the band, replacing
                the general rule on individual pay for this base only.
            rateo_excluded: Elements paid monthly but excluded from the rateo.
            supplement: Whether the base is that of a maggiorazione, which a
                CCNL of :attr:`IndividualInBase.HOUR_ONLY` computes without
                the individual elements and which holds the minimum profit
                of a pieceworker.
            overtime: Whether the base is that of the overtime hour, which
                holds the rateo of ``hourly_base_yearly_payments``.

        Returns:
            The hourly base; the event is rejected (``reject_underived``)
            when it cannot be derived on ``day``, or when the worker has
            individual elements and the CCNL rule on them is not verified.
        """
        parts = self._parts(day)
        if isinstance(parts, str):
            reject_underived(field, feature, day, parts)
        _, chain, supplements, divisor = parts
        named = method or level_method(self.level, supplements.hourly_base_method)
        left_out = supplements.hourly_base_excluded if excluded is None else excluded
        elements = supplements.hourly_base_elements
        codes = supplements.hourly_base_allowances if method is None else None
        parts_of_base = with_hourly_rates(
            components(chain, named, left_out, allowances=codes),
            chain,
            elements.by_hour,
            day,
            divisor,
        )
        personal = individual(chain)
        state = "none"
        if individual_codes is not None:
            selected, state = named_individual(personal, individual_codes)
            parts_of_base += selected
        elif personal:
            rule = supplements.individual_elements
            if rule is None or rule.provenance.status not in _SOURCED:
                reject_underived(
                    field,
                    feature,
                    day,
                    f"the CCNL ({self.ruleset}) does not say whether the "
                    "individual elements of the worker enter the hourly base",
                )
            selected, state = ruled_individual(
                personal, rule, method, supplement=supplement
            )
            parts_of_base += selected
        if overtime:
            parts_of_base += rateo(
                parts_of_base,
                supplements,
                part_time=self.part_time,
                excluded=rateo_excluded,
            )
        monthly = sum((v for _, v in parts_of_base), Decimal(0))
        rate = monthly / divisor
        base = HourlyBase(rate, monthly, divisor, named, parts_of_base, state)
        if not supplement:
            return base
        base = base.for_premium(elements.hour_only)
        return base.plus(PIECEWORK, piecework_in_premiums(self, day))
