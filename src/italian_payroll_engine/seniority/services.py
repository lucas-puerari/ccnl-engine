"""Seniority of a run: whether it is known, required and what it pays.

The recognised seniority is a fact of the employment
(:class:`~italian_payroll_engine.employment.fact.inputs.SeniorityFact`),
aged to the first day of the competence month.  It is required only when
the level pays seniority increments to the worker's category, or holds an
allowance gated by months of service.  The run always records a
``seniority`` decision whose reason is one of :data:`REASONS`.

Without a required fact the run leaves the increments and the gated
allowances out of its amounts: the decision carries no amount and an
incomplete issue names the missing fact, so the result is not payable.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.capability.rule.services import contract_rules
from italian_payroll_engine.compensation.element.rules import service_gated_allowances
from italian_payroll_engine.compensation.payment_day.rules import service_pay_date
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.seniority.category.rules import increments_category_issue
from italian_payroll_engine.seniority.cohort.rules import (
    frozen_increments_issue,
    frozen_unstated,
)
from italian_payroll_engine.seniority.credit.rules import credited_increment_months
from italian_payroll_engine.seniority.promotion.policies import converted_award_missing
from italian_payroll_engine.seniority.rules import (
    NOT_APPLICABLE_BY_CONTRACT,
    increments_apply,
    term_excluded,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.seniority.inputs import (
        SeniorityFact,
    )

__all__ = [
    "CAPABILITY",
    "FACT",
    "INCREMENTS_APPLIED",
    "NOT_APPLICABLE_BY_CONTRACT",
    "REASONS",
    "REQUIRED_FACT_MISSING",
    "ZERO_CONFIRMED",
    "RunSeniority",
    "run_seniority",
    "seniority_decision",
    "seniority_months_at",
]

CAPABILITY = "seniority"
FACT = "seniority"
ZERO_CONFIRMED = "zero_confirmed"
INCREMENTS_APPLIED = "increments_applied"
REQUIRED_FACT_MISSING = "required_fact_missing"
#: Every reason a seniority decision can carry.
REASONS = frozenset({
    NOT_APPLICABLE_BY_CONTRACT,
    ZERO_CONFIRMED,
    INCREMENTS_APPLIED,
    REQUIRED_FACT_MISSING,
})
_NONE = "none"


def seniority_months_at(
    fact: SeniorityFact | None, competence: date, mid_month_days: int | None = None
) -> int | None:
    """Return the months of recognised service a run counts.

    With ``mid_month_days``, a month completed in the competence month with
    more than those days of it left counts from its first day.

    Returns:
        The months completed by ``competence``, the first day of the
        competence month, zero when the service starts within the month, or
        by the last day that leaves more than ``mid_month_days``; ``None``
        when the seniority is not known.
    """
    if fact is None:
        return None
    months = fact.months_in_month(competence.year, competence.month)
    if mid_month_days is None:
        return months
    last = calendar.monthrange(competence.year, competence.month)[1]
    day = date(competence.year, competence.month, last - mid_month_days - 1)
    return max(months, fact.service_months_on(day) or 0)


@dataclass(frozen=True)
class RunSeniority:
    """Whether the seniority of a run is known and needed, and what it pays.

    Attributes:
        fact: Recognised seniority of the request, if supplied.
        months: Months of service the run counts, ``None`` when unknown.
        increments: Whether the level pays increments to the worker.
        gated: Codes of the allowances gated by months of service.
        amount: Seniority amount of the run's pay chain.
        source: Location of the seniority rules of the CCNL.
        apprenticeship_missing: Whether a credited past apprenticeship has
            an unknown duration: the increments count the service alone.
        category_missing: Whether the increments differ by a category the
            run does not know: they are left out.
        category: Category of the worker, ``None`` when unknown.
        assessment_missing: Whether the run pays a step without its assessment.
        converted_missing: Whether the restarted clock needs the converted award.
        frozen_missing: Whether the worker keeps increments of an old
            renewal the run does not know: the amount is the later staff's.
    """

    fact: SeniorityFact | None
    months: int | None
    increments: bool
    gated: tuple[str, ...]
    amount: Decimal
    source: SourceLocation | None
    apprenticeship_missing: bool = False
    category_missing: bool = False
    category: WorkerCategory | None = None
    frozen_missing: bool = False
    assessment_missing: bool = False
    converted_missing: bool = False

    @property
    def required(self) -> bool:
        """Whether the pay of the run depends on the seniority."""
        return self.increments or bool(self.gated)

    @property
    def missing(self) -> bool:
        """Whether the run needs a seniority it was not given."""
        return self.fact is None and self.required

    @property
    def reason(self) -> str:
        """Reason code of the seniority decision."""
        if (
            self.missing
            or self.category_missing
            or self.frozen_missing
            or self.converted_missing
        ):
            return REQUIRED_FACT_MISSING
        if not self.increments:
            return NOT_APPLICABLE_BY_CONTRACT
        return INCREMENTS_APPLIED if self.amount else ZERO_CONFIRMED

    def issue(self) -> CalculationIssue | None:
        """Return the issue of a run without its seniority or its credit.

        Returns:
            An incomplete issue naming ``seniority``, or
            ``category`` when the increments differ by it, or
            ``earned`` when the frozen increments are not stated, or
            ``apprenticeship_months`` when only the credited apprenticeship
            is unknown, or ``None``.
        """
        if self.category_missing:
            return increments_category_issue(CAPABILITY, self.source)
        if self.converted_missing or self.frozen_missing:
            return self._earned_issue()
        if self.apprenticeship_missing and not self.missing:
            return CalculationIssue(
                code="apprenticeship_duration_unknown",
                capability=CAPABILITY,
                message=(
                    "the CCNL credits past apprenticeship towards seniority "
                    "increments: the increments shown count the service only; "
                    "state its completed duration, or zero when there was no "
                    "preceding apprenticeship"
                ),
                status=CalculationStatus.PROVISIONAL,
                blocks=False,
                source=self.source,
                fact="apprenticeship_months",
            )
        if self.assessment_missing:
            return CalculationIssue(
                code="step_assessment_assumed",
                capability=CAPABILITY,
                message=(
                    "the salary step assumes a positive assessment; state zero "
                    "months of adjustment to confirm it, or state the documented delay"
                ),
                status=CalculationStatus.PROVISIONAL,
                blocks=False,
                source=self.source,
                fact="step_months_adjustment",
            )
        if not self.missing:
            return None
        gated = ", ".join(self.gated) or _NONE
        return CalculationIssue(
            code="seniority_unknown",
            capability=CAPABILITY,
            message=(
                "the level pays seniority increments or allowances gated by "
                f"months of service (gated: {gated}): without the recognised "
                "seniority they are undetermined, the amounts shown leave "
                "them out"
            ),
            status=CalculationStatus.INCOMPLETE,
            source=self.source,
            fact=FACT,
        )

    def _earned_issue(self) -> CalculationIssue:
        """Explain why the stated steps are required.

        Returns:
            The blocker for a missing converted or frozen award.
        """
        if not self.converted_missing:
            return frozen_increments_issue(CAPABILITY, self.source, self.category)
        return CalculationIssue(
            code="missing_fact",
            capability=CAPABILITY,
            message=(
                "State the converted award in SeniorityFact.earned, even if zero."
            ),
            status=CalculationStatus.INCOMPLETE,
            source=self.source,
            fact="earned",
        )


def run_seniority(ctx: RunContext) -> RunSeniority:
    """Return the seniority of the run of ``ctx``.

    Returns:
        The fact, the months counted, what the level pays by seniority and
        the seniority amount of the chain.
    """
    ccnl, level = ctx.contract.ccnl, ctx.contract.level
    rules = ccnl.parameters.seniority_increments
    request = ctx.request
    day = service_pay_date(ctx.contract.tctx.pay, ccnl, request.employment_period)
    months = seniority_months_at(request.seniority, day, rules.mid_month_days)
    credited = credited_increment_months(months, rules, request)
    increments = not term_excluded(rules, request.contract_type) and increments_apply(
        rules,
        level.code,
        ctx.worker_category,
        apprentice=isinstance(request.contract_type, Apprentice),
    )
    return RunSeniority(
        fact=request.seniority,
        months=credited,
        increments=increments,
        gated=tuple(
            a.code for a in service_gated_allowances(level, request.held_roles)
        ),
        amount=ctx.chain.seniority,
        assessment_missing=(
            rules.requires_step_assessment
            and bool(ctx.chain.seniority)
            and request.seniority is not None
            and request.seniority.step_months_adjustment is None
        ),
        source=None if rules.provenance is None else rules.provenance.location,
        converted_missing=increments
        and converted_award_missing(
            rules,
            level.code,
            request.seniority,
            getattr(request.employment_period, "started_on", None),
            ctx.contract.tctx.pay,
        ),
        category_missing=ctx.regular_chain.seniority_by_category,
        category=ctx.worker_category,
        frozen_missing=(increments or not rules.maximum_count)
        and frozen_unstated(rules, request, ctx.worker_category),
        apprenticeship_missing=(
            months is not None
            and rules.apprenticeship_credit_share is not None
            and not isinstance(request.contract_type, Apprentice)
            and (
                request.seniority is None
                or request.seniority.apprenticeship_months is None
            )
            and not term_excluded(rules, request.contract_type)
            and increments_apply(
                rules,
                level.code,
                ctx.worker_category,
                apprentice=False,
            )
        ),
    )


def seniority_decision(ctx: RunContext, run: RunSeniority) -> CalculationDecision:
    """Return the decision of the seniority of the run.

    A run without its required seniority is provisional, as the amount it
    shows may change once the fact is supplied; the decision carries no
    amount and the issue names the fact.  An unstated apprenticeship leaves
    the decision final on the service alone: a notice names it.

    Returns:
        A decision with one of the :data:`REASONS` and, unless the fact is
        missing, the seniority amount of the run.
    """
    ((rule, _provenance),) = contract_rules(ctx)[CAPABILITY]
    ruleset = ctx.contract.ccnl.ruleset
    fact = run.fact
    inputs: dict[str, Decimal | str] = {
        "months": _NONE if fact is None else str(fact.months),
        "as_of": _NONE if fact is None else fact.as_of.isoformat(),
        "source": _NONE if fact is None else fact.source.value,
        "months_at_run": _NONE if run.months is None else str(run.months),
        "apprenticeship_months": (
            _NONE
            if fact is None or fact.apprenticeship_months is None
            else str(fact.apprenticeship_months)
        ),
        "increments_apply": str(run.increments).lower(),
        "gated_allowances": ",".join(run.gated) or _NONE,
    }
    return CalculationDecision(
        capability=CAPABILITY,
        status=(
            CalculationStatus.PROVISIONAL
            if run.reason == REQUIRED_FACT_MISSING
            else CalculationStatus.FINAL
        ),
        reason_code=run.reason,
        rule=rule,
        rule_version=(
            str(ctx.contract.tctx.competence.year)
            if ruleset is None
            else ruleset.version
        ),
        inputs=inputs,
        source=run.source,
        amount=None if run.reason == REQUIRED_FACT_MISSING else run.amount,
    )
