"""Public input of the runs of one competence year and their payment dates."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from types import MappingProxyType
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.inputs import CalendarOverride
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.calendar.tax_year.rules import (
    DEFAULT_PAYMENT_DAY,
    LAST_PAYMENT_DAY,
    monthly_payment_date,
)
from italian_payroll_engine.collection.validators import (
    items_of_type,
)
from italian_payroll_engine.employer.inputs import EmployerProfile
from italian_payroll_engine.employment.change.inputs import EmploymentChange, timeline
from italian_payroll_engine.employment.change.services import Timeline
from italian_payroll_engine.employment.inputs import Employment
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.leave.study.validators import study_permit_errors
from italian_payroll_engine.period.inputs import PeriodFacts
from italian_payroll_engine.period.request.events.validators import (
    once_per_employment_errors,
    paternity_errors,
    reinstatement_overlap_errors,
    repeated_paternity_errors,
    shared_day_errors,
)
from italian_payroll_engine.run.models import PayrollRun, PayrollRunId
from italian_payroll_engine.types import FrozenDict
from italian_payroll_engine.validators import (
    reject,
    require_instances,
    require_int,
)
from italian_payroll_engine.year.competence.apprentice.rules import employment_on
from italian_payroll_engine.year.competence.validators import run_key, runs_keyed

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent

__all__ = ["CompetenceYearPlan"]

_FEATURE = "competence_year_plan"
_OWNER = "CompetenceYearPlan"

type RunKeyed[V] = Mapping[int, V] | Mapping[str, V] | Mapping[int | str, V]


def _a_date(value: object, path: str) -> date:
    if isinstance(value, datetime) or not isinstance(value, date):
        reject(path, "a date (not a datetime)", value, feature=_FEATURE)
    return value


@dataclass(frozen=True)
class CompetenceYearPlan:
    """The runs of one competence year, their facts and when each is paid.

    The runs follow from the calendar and the employment period: the twelve
    months and the extra months of :attr:`year`.  Each run takes its
    :class:`PeriodFacts` from :attr:`periods` and, when it has no entry,
    from :attr:`default_facts`.  Each run is paid on :attr:`payment_day` of
    its own month unless :attr:`payment_dates` says otherwise; the payment
    date sets the tax year of the run (TUIR art. 51 c. 1), so December paid
    on 13 January of the next year is income of the next tax year.

    Attributes:
        year: The competence year of the runs.
        employment: Contract, level and worker facts.
        employer: The employer.  Required: its headcount selects the INPS
            rate tier.
        prior_year: Prior-year income and waivers.  Defaults to unknown
            income and no waiver.
        current_year: Income beyond this employment of the tax year of the
            runs, read by the family deductions; runs paid in another tax
            year ignore it.  Its INPS base of other employments counts
            toward the massimale of the runs of the same competence year.
            ``None`` means not known.
        periods: Facts per run the year computes (another raises when it is
            calculated), keyed by run id (``"2026-12-thirteenth"``, any run
            kind) or by month 1-12 (its regular run).  :attr:`facts_by_run`
            holds them keyed by run id.  The plan keeps a read-only copy:
            changing the mapping passed in, or mutating this one, cannot
            change the runs it calculates.  An entry replaces
            :attr:`default_facts` for its run: repeat the jurisdiction and
            family in it, e.g. ``replace(default_facts, events=...)``.
        default_facts: Facts of every run without an entry in
            :attr:`periods`, extra-month runs included.  Must carry no event.
        calendar_override: A calendar that replaces the CCNL standard one,
            with its reason.  ``None`` runs the standard calendar.  An
            override that drops or lowers an extra month the CCNL grants, or
            does not match its reason, raises when the year is calculated.
        payment_day: Day of the run month on which a run is paid, 1-28,
            unless :attr:`payment_dates` names its date or the CCNL fixes
            the day of its quattordicesima (Commercio: 1 July) and the plan
            has no :attr:`calendar_override`.
        payment_dates: Payment date per run, keyed like :attr:`periods`:
            ``{12: date(2027, 1, 13)}`` pays the December salary on 13
            January 2027. Dates cannot precede their run month, and the
            whole plan must preserve competence order (ties use run order).
        employment_changes: Changes of level, weekly hours or category
            during :attr:`year`, one a month in date order (a list is
            accepted), from the first day, or any day for a promotion: its
            month pays each level for its days (see ``compensation.change``).
            The extra months pay the level in force when they are paid, and
            each stretch of their rateo at the hours it was accrued at.
        opening_state: State the first run opens with, read by
            ``calculate_competence_year``.  ``None`` is the zero state, the
            fact only for an employment whose stated start falls in
            :attr:`year`; otherwise the runs have a ``missing_fact
            opening_state`` blocker.  Pass ``close_tax_year()`` of the
            previous tax year, imported balances,
            or the ``next_opening_state`` of the previous competence year
            when its December was paid in this tax year.  A state that
            already closed some runs of :attr:`year` with the same payment
            resumes after them.  Leave it ``None`` in a ``TaxYearPlan``,
            which carries its own.

    Raises:
        InvalidInputError: When a field is not of its type, a key of
            :attr:`periods` or :attr:`payment_dates` is not a month or a
            run id of :attr:`year`, two keys name the same run, an
            employment change is not valid (see
            :func:`~italian_payroll_engine.employment.change.inputs.timeline`),
            :attr:`default_facts` carries events, a payment date precedes
            its run month, or ``payment_day`` is outside 1-28.
    """

    year: int
    employment: Employment
    employer: EmployerProfile
    prior_year: PriorYearTaxFacts = field(default_factory=PriorYearTaxFacts)
    current_year: CurrentYearTaxFacts | None = None
    periods: RunKeyed[PeriodFacts] = field(default_factory=dict)
    default_facts: PeriodFacts = field(default_factory=PeriodFacts)
    calendar_override: CalendarOverride | None = None
    payment_day: int = DEFAULT_PAYMENT_DAY
    payment_dates: RunKeyed[date] = field(default_factory=dict)
    employment_changes: tuple[EmploymentChange, ...] = ()
    opening_state: PeriodState | None = None
    _timeline: Timeline = field(init=False, repr=False, compare=False, default=())
    _facts_by_run: dict[str, PeriodFacts] = field(
        init=False, repr=False, compare=False, default_factory=dict
    )
    _dates_by_run: dict[str, date] = field(
        init=False, repr=False, compare=False, default_factory=dict
    )

    def __post_init__(self) -> None:  # noqa: D105
        require_int(
            self.year, f"{_OWNER}.year", feature=_FEATURE, minimum=1970, maximum=9998
        )
        require_instances(
            _OWNER,
            (
                ("employment", self.employment, Employment, False),
                ("employer", self.employer, EmployerProfile, False),
                ("prior_year", self.prior_year, PriorYearTaxFacts, False),
                ("current_year", self.current_year, CurrentYearTaxFacts, True),
                ("default_facts", self.default_facts, PeriodFacts, False),
                ("calendar_override", self.calendar_override, CalendarOverride, True),
                ("opening_state", self.opening_state, PeriodState, True),
            ),
            feature=_FEATURE,
        )
        require_int(
            self.payment_day,
            f"{_OWNER}.payment_day",
            feature=_FEATURE,
            minimum=1,
            maximum=LAST_PAYMENT_DAY,
        )
        if self.default_facts.events:
            msg = (
                "default_facts must carry no event: it applies to every run "
                "without an entry in periods; put events in periods"
            )
            raise InvalidInputError(
                msg, field=f"{_OWNER}.default_facts", feature=_FEATURE
            )
        for name in ("periods", "payment_dates"):
            value = getattr(self, name)
            if isinstance(value, Mapping):
                object.__setattr__(self, name, FrozenDict(value))
        facts = items_of_type(PeriodFacts, feature=_FEATURE)
        by_run = runs_keyed(self.year, self.periods, "periods", facts)
        object.__setattr__(self, "_facts_by_run", FrozenDict(by_run))
        stated = tuple(e for f in by_run.values() for e in f.events)
        parts = (
            *(p for f in by_run.values() for p in repeated_paternity_errors(f.events)),
            *paternity_errors(stated),
            *shared_day_errors(stated),
            *reinstatement_overlap_errors(stated),
            *study_permit_errors(stated),
            *once_per_employment_errors(stated),
        )
        if parts:
            raise InvalidInputError(
                "; ".join(parts), field=f"{_OWNER}.periods", feature=_FEATURE
            )
        dates = runs_keyed(self.year, self.payment_dates, "payment_dates", _a_date)
        for run_id, paid_on in dates.items():
            PaymentId(PayrollRunId.parse(run_id), paid_on)
        object.__setattr__(self, "_dates_by_run", FrozenDict(dates))
        changes = timeline(
            self.employment,
            self.employment_changes,
            self.year,
            f"{_OWNER}.employment_changes",
        )
        object.__setattr__(self, "employment_changes", tuple(self.employment_changes))
        object.__setattr__(self, "_timeline", ((date.min, self.employment), *changes))
        period = self.employment.employment_period
        if period is None or period.started_on.year < self.year:
            self.employment.check_seniority_in(self.year, 1)
        elif period.started_on.year == self.year:
            self.employment.check_seniority_in(self.year, period.started_on.month)

    @property
    def timeline(self) -> Timeline:  # noqa: D102 - the employment from each date
        return self._timeline

    def employment_for(
        self, run: PayrollRun, paid_on: date, pay_until: date | None = None
    ) -> Employment:
        """Return the employment of ``run`` paid on ``paid_on``.

        ``pay_until`` is the last day of the month whose pay an extra month is,
        by a clause of the CCNL.

        Returns:
            :func:`~italian_payroll_engine.year.competence.apprentice.rules.employment_on`.
        """
        return employment_on(self._timeline, run, paid_on, self.year, pay_until)

    def facts_for(self, run: PayrollRun) -> PeriodFacts:
        """Return the facts of ``run``.

        Returns:
            The entry of :attr:`periods` for the run, else
            :attr:`default_facts`.
        """
        return self._facts_by_run.get(run.run_id, self.default_facts)

    def with_events(self, run: int | str, *events: WorkEvent) -> CompetenceYearPlan:
        """Return the plan with ``events`` added to the facts of ``run``.

        The run keeps its facts, or :attr:`default_facts`, and adds the
        events.  A change of residence or family is stated in :attr:`periods`.

        Args:
            run: A month 1-12 or a run id of :attr:`year`, as :attr:`periods`.
            events: The events to add, after those the run has.

        Returns:
            A new plan; this one is unchanged.
        """
        run_id = run_key(self.year, run, f"{_OWNER}.with_events")
        facts = self._facts_by_run.get(run_id, self.default_facts)
        added = replace(facts, events=(*facts.events, *events))
        return replace(self, periods={**self._facts_by_run, run_id: added})

    def payment_for(self, run: PayrollRun) -> PaymentId:
        """Return the payment of ``run``: the run and the day it is paid.

        Returns:
            The entry of :attr:`payment_dates` for the run, else
            :attr:`payment_day` of the run month.
        """
        paid_on = self._dates_by_run.get(run.run_id)
        if paid_on is None:
            paid_on = monthly_payment_date(run.year, run.month, self.payment_day)
        return PaymentId(run.identifier, paid_on)

    @property
    def facts_by_run(self) -> Mapping[str, PeriodFacts]:
        """Entries of :attr:`periods` keyed by run id, e.g. ``"2026-03-regular"``."""
        return MappingProxyType(self._facts_by_run)

    @property
    def dated_runs(self) -> frozenset[str]:
        """Run ids :attr:`payment_dates` names."""
        return frozenset(self._dates_by_run)
