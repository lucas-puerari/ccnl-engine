"""Rules and facts of a run that a sickness episode is paid with."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.rules import SUNDAY
from italian_payroll_engine.sickness.models import SicknessHistory

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.absence.models import DailyDivisorMethod
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.calendar.holiday.models import NationalHolidays
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.sickness.base.models import RegimeDailyBase
    from italian_payroll_engine.sickness.cure.models import ThermalCure
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.notice.models import NoticeSickness
    from italian_payroll_engine.sickness.short.models import ShortSicknessDeductions

__all__ = ["DailyQuota", "SicknessTerms"]


@dataclass(frozen=True)
class DailyQuota:
    """The CCNL daily quota a sick day is deducted and paid with.

    Attributes:
        method: Daily divisor method of the CCNL absence rule.
        divisor: Days (``by_26``, ``by_30``, ``by_month_hours``) or hours
            (``by_hourly``) of one monthly pay.
        daily_hours: Hours of one payable day, ``by_hourly`` only.
        rest_day: ``date.weekday()`` of the weekly rest of the worker, the
            day of the week without a quota.
        days_off: Weekdays a vertical part time does not work, on which a
            waiting day takes nothing off
            (:func:`~italian_payroll_engine.sickness.term.pattern.rules.with_days_off`).
        ordinary_days: Divisor dates assigned to reported dates for ordinary pay.
        week_assumed: Whether a schedule-sensitive quota assumed a six-day week.
    """

    method: DailyDivisorMethod
    divisor: Decimal
    daily_hours: Decimal | None = None
    rest_day: int = SUNDAY
    days_off: frozenset[int] = frozenset()
    ordinary_days: Mapping[date, tuple[date, ...]] = field(default_factory=dict)
    week_assumed: bool = False


@dataclass(frozen=True)
class SicknessTerms:
    """What a run pays a sickness episode with.

    The defaults describe a run that cannot pay sickness: it posts no
    monthly pay.

    Attributes:
        employed: First and last employed day of the month whose monthly
            pay the run posts; ``None`` when the run posts none.
        history: Episodes recorded by earlier runs.
        counted: Units of the monthly pay deducted by the episodes
            processed earlier in the run.
        rules: INPS and CCNL rules; ``None`` when the CCNL defines no
            sickness rule.
        quota: Daily quota of the CCNL; ``None`` without an absence rule.
        chain: Pay chain of a fully employed month the quota divides.
        therapy_monthly_pay: Monthly components of the target on certified
            therapy dates, when those dates use the contractual hourly quota.
        rule: Identifier of the CCNL sickness rule.
        rule_version: Version of the CCNL ruleset.
        source: Location of the CCNL sickness rule, if recorded.
        cover_fact: Public fact whose absence leaves INPS cover unknown
            (``category``), ``None`` when cover is known or the bundle has
            no rule for the worker.
        fixed_term: Whether the contract is fixed-term.
        apprentice: Whether the contract is an apprenticeship.
        employee_rate: INPS rate of the worker, which grosses up the INPS
            share of a CCNL integrating the net daily pay.
        category: Category of the worker, which selects the divisor of the
            INPS daily base; ``None`` when unknown.
        monthly_payments: Monthly payments a year of the CCNL, by date
            (``additional_months``), read by the INPS daily base.
        daily_base: The daily base of the INPS regime of the CCNL; ``None``
            for the general one, on the month before the illness.
        holidays: National holidays, which INPS does not pay as sick days
            in the cases
            :func:`~italian_payroll_engine.sickness.base.rules.indemnified_days`
            states; ``None`` when unknown.
        paid_by_the_hour: Whether the run pays the worker by the hour
            worked: the sick hours are not among them, so the sick days
            deduct nothing from the pay.
        weekly_hours: Contracted weekly hours for a direct hourly sick-pay
            coefficient; ``None`` uses the clause's full-time week.
        hourly_chain: Full-time hourly wage components before part-time
            proration; the contracted hours scale these exactly once.
        short_unstated: Deductions on short events the CCNL sets and the
            employer neither applies nor refuses: a short event notices them.
        fund_unstated: Whether the integration is left out because the
            employer does not state whether a cassa extra legem pays it.
        section_unstated: Whether the CCNL pays the sickness of a legacy
            section apart and the employer does not state its section: the
            run pays the section in force.
        reference_wages: Contractual daily wage of each year the CCNL target
            is of, derived from the pay of the worker
            (:func:`~italian_payroll_engine.sickness.wage.rules.derived_wages`); a wage
            the episode states takes precedence.
        agreed_share: Monthly pay of the CCNL treatment beyond ``chain``: the
            pay share of an agreed diaria, which no sick day is paid
            (Commercio, operatori di vendita arts. 11 and 12).  It enters
            neither the deduction nor the INPS indemnity.
        piecework: Average piecework profit of each day away, on the same terms.
        category_holidays: Holidays some categories are paid in full, when
            the one of the worker is not known.
        thermal_cure: The clause on the thermal cures, if the CCNL has one.
        notice_sickness: The clause on an illness of the notice, if any.
        notice_due: Whether the employment ends by an act that opens a notice.
        reduced_monthly_exclusion: Amount to take out of the reduced employer
            target per whole month, already scaled to the contracted hours.
    """

    employed: tuple[date, date] | None = None
    history: SicknessHistory = field(default_factory=SicknessHistory)
    counted: Decimal = Decimal(0)
    rules: SickPayRules | None = None
    quota: DailyQuota | None = None
    chain: MonthlyPayChain | None = None
    therapy_monthly_pay: Decimal | None = None
    rule: str = "work_rules.sickness_rules"
    rule_version: str = "bundle"
    source: SourceLocation | None = None
    cover_fact: str | None = None
    fixed_term: bool = False
    apprentice: bool = False
    employee_rate: Decimal = Decimal(0)
    paid_by_the_hour: bool = False
    weekly_hours: Decimal | None = None
    hourly_chain: MonthlyPayChain | None = None
    category: WorkerCategory | None = None
    monthly_payments: TimeSeries | None = None
    daily_base: RegimeDailyBase | None = None
    holidays: NationalHolidays | None = None
    short_unstated: ShortSicknessDeductions | None = None
    fund_unstated: bool = False
    section_unstated: bool = False
    reference_wages: dict[int, Decimal] = field(default_factory=dict)
    agreed_share: Decimal = Decimal(0)
    piecework: Mapping[date, Decimal] = field(default_factory=dict)
    category_holidays: frozenset[date] = frozenset()
    thermal_cure: ThermalCure | None = None
    notice_sickness: NoticeSickness | None = None
    notice_due: bool = False
    reduced_monthly_exclusion: Decimal = Decimal(0)
    roles: frozenset[str] = frozenset()
