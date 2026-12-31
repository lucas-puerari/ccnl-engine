"""Decisions and rule sources of the extra-month ratei a run counted.

An extra-month run pays the rateo of its window; a run of the termination
month may also liquidate the ratei of the extra months not yet paid.  Each
of these accruals records one ``base_salary`` decision with reason
``extra_month_ratei_counted``: the window, the qualifying months, and the
month-qualification rule they were counted with (threshold, comparison and
whether it is the CCNL clause or the engine default).

The rule is a payable rule of ``base_salary`` only when it decided the
amount: when a month of the window accrued for part of its days.  A window
of whole months counts the same under any threshold.

An absence whose suspension of accrual is not stated counts as accruing.
When counting it as suspending would change the months, the rateo is
undetermined: its decision is provisional, with the reason
``required_fact_missing``, and an issue names ``suspends_accrual``.  The
engine does not decide which absences suspend accrual under the CCNL.
The ratei a run liquidates at the termination without the absences of the
earlier months of the window are provisional for the same reason, with
the reason of their issue, ``termination_window_absences_unknown``.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.raccordo.services import (
    erc_decisions,
    erc_rules,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.decision.rules import _ccnl_rule
from italian_payroll_engine.extra_month.liquidation.services import (
    ABSENCES_UNKNOWN,
    _pays_month,
    settlement_issues,
)
from italian_payroll_engine.extra_month.probation.rules import excludes_ordinary
from italian_payroll_engine.extra_month.qualification.services import (
    worker_probation_exit,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.run.models import (
    PayrollRun,
    PayrollRunId,
    RunKind,
    run_identifier,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.extra_month.models import MonthAccrualRule
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["accrual_decisions", "accrual_issue", "accrual_rules", "run_accruals"]

REASON_CODE = "extra_month_ratei_counted"
UNDETERMINED_CODE = "required_fact_missing"
FACT = "suspends_accrual"


def run_accruals(ctx: RunContext) -> tuple[ExtraMonthAccrual, ...]:
    """Return the accruals the run pays: its own rateo, then the settlements.

    Returns:
        The rateo of an extra-month run, if any, and the ratei liquidated
        on the run.
    """
    own = () if ctx.accrual is None else (ctx.accrual,)
    return own + ctx.settlements


def _origin(rule: MonthAccrualRule) -> str:
    """Return where the threshold of ``rule`` comes from.

    Returns:
        ``ccnl`` for a sourced CCNL clause, ``engine_default`` for the
        default applied without one, ``request`` for a rule the caller
        built.
    """
    if rule.provenance is None:
        return "request"
    if rule.provenance.status is ProvenanceStatus.MISSING:
        return "engine_default"
    return "ccnl"


def accrual_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Return one decision per accrual the run pays.

    Returns:
        The decisions, in :func:`run_accruals` order; provisional with the
        reason ``required_fact_missing`` for an undetermined accrual; then
        the decision of the ERC paid with the tredicesima, if any.
    """
    contract = ctx.contract
    version = _ccnl_rule(contract.ccnl, contract.tctx.competence.year)[1]
    issues = settlement_issues(ctx.request, contract.ccnl, ctx.settlements)
    open_window = any(i.code == ABSENCES_UNKNOWN for i in issues)
    unsettled = ctx.settlements if open_window else ()
    return (
        tuple(
            CalculationDecision(
                capability="base_salary",
                status=(
                    CalculationStatus.PROVISIONAL
                    if accrual.undetermined or accrual in unsettled
                    else CalculationStatus.FINAL
                ),
                reason_code=(
                    UNDETERMINED_CODE
                    if accrual.undetermined
                    else ABSENCES_UNKNOWN
                    if accrual in unsettled
                    else REASON_CODE
                ),
                rule=accrual.rule.rule,
                rule_version=version,
                inputs={
                    "kind": accrual.kind.value,
                    "window_start": accrual.window.start.isoformat(),
                    "window_end": accrual.window.end.isoformat(),
                    "months": str(accrual.months),
                    "day_units": accrual.day_units,
                    "partial_months": str(accrual.partial_months),
                    "fraction": accrual.fraction,
                    "min_days": str(accrual.rule.min_days or "none"),
                    "comparison": accrual.rule.comparison.value,
                    "working_days": str(accrual.rule.working_days).lower(),
                    "rule_origin": _origin(accrual.rule),
                    **_weight_inputs(ctx, accrual),
                },
                source=(
                    None
                    if accrual.rule.provenance is None
                    else accrual.rule.provenance.location
                ),
            )
            for accrual in run_accruals(ctx)
        )
        + probation_exit_decisions(ctx.request, contract.ccnl)
        + erc_decisions(ctx)
    )


def probation_exit_decisions(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> tuple[CalculationDecision, ...]:
    """Explain the excluded ordinary installment or final settlement.

    Returns:
        A sourced zero for each excluded installment, without denying the
        same installment again on the final run if already closed.
    """
    period = request.employment_period
    if period is None or period.ended_on is None:
        return ()
    end = period.ended_on
    month = request.period_id
    run = run_identifier(request.run, month.year, month.month)
    clause = worker_probation_exit(request, ccnl)
    if clause is None:
        return ()
    kinds: tuple[str, ...]
    if run.kind in {RunKind.THIRTEENTH, RunKind.FOURTEENTH}:
        kind = ExtraMonthKind(run.kind.value)
        kinds = (kind.value,) if excludes_ordinary(clause, kind) else ()
        scope = "ordinary_run"
    else:
        regular = PayrollRun.regular(end.year, end.month).identifier
        if (run.year, run.month) != (end.year, end.month) or not _pays_month(
            request, run, regular
        ):
            return ()
        closed = request.opening_state.accrual.competence_runs
        kinds = tuple(
            kind
            for kind in sorted(extra.value for extra in clause.kinds)
            if PayrollRunId(end.year, end.month, RunKind(kind)) not in closed
        )
        scope = "termination_settlement"
    name, version = _ccnl_rule(ccnl, end.year)
    return tuple(
        CalculationDecision(
            capability="base_salary",
            status=CalculationStatus.FINAL,
            reason_code="extra_month_not_owed_on_probation_exit",
            rule=f"{name}:parameters.probation_exit_exclusion",
            rule_version=version,
            amount=Decimal(0),
            inputs={
                "kind": kind,
                "ended_on": end.isoformat(),
                "scope": scope,
            },
            source=clause.provenance.location,
        )
        for kind in kinds
    )


def _weight_inputs(
    ctx: RunContext, accrual: ExtraMonthAccrual
) -> dict[str, Decimal | str]:
    """Return what scales the ratei: the run's hours and the state's window.

    Returns:
        ``scale`` (the factor of hours and leave share the ratei are paid
        at), ``hours_ratio`` of the run, and the window the run opens with:
        its last day, the ratei matured, liquidated and weighted, and
        whether its days are known (``"none"`` without a window).
    """
    request = ctx.request
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    ratio = "none" if hours is None or full is None else hours.value / full.value
    window = next(
        (
            w
            for w in request.opening_state.accrual.extra_month_windows
            if (w.kind, w.payment_year) == (accrual.kind, accrual.window.end.year)
        ),
        None,
    )
    state: dict[str, Decimal | str] = dict.fromkeys(
        ("state_through", "state_matured", "state_liquidated", "state_weighted"),
        "none",
    )
    state["state_days_known"] = "none"
    if window is not None:
        state = {
            "state_through": window.through.isoformat(),
            "state_matured": window.matured,
            "state_liquidated": window.liquidated,
            "state_weighted": "none" if window.weighted is None else window.weighted,
            "state_days_known": str(window.days_known).lower(),
        }
    return {"scale": accrual.scale, "hours_ratio": ratio, **state}


def accrual_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of a rateo an unknown absence changes.

    Returns:
        An incomplete issue naming ``suspends_accrual`` when an accrual the
        run pays is undetermined; else the provisional issue of a window
        that starts before the absences the state knows; else ``None``.
    """
    accruals = run_accruals(ctx)
    kinds = [a.kind.value for a in accruals if a.undetermined]
    if not kinds:
        return _history_issue(ctx, accruals)
    return CalculationIssue(
        code="accrual_suspension_unknown",
        capability="base_salary",
        message=(
            f"the ratei of {', '.join(kinds)} depend on absences whose "
            "suspension of accrual is not stated: the amounts shown count "
            "them as accruing; state AbsenceEvent.suspends_accrual"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=FACT,
    )


def _history_issue(
    ctx: RunContext, accruals: tuple[ExtraMonthAccrual, ...]
) -> CalculationIssue | None:
    """Return the issue of a rateo whose window the state knows only in part.

    A state of an earlier schema, or imported without its windows, knows
    the absences from ``extra_month_windows_known_from`` only: a window that
    starts before it, with no record of its own, counts its earlier months
    as accruing.

    Returns:
        A provisional issue naming the extra months, ``None`` when none.
    """
    state = ctx.request.opening_state.accrual
    known_from = state.extra_month_windows_known_from
    if known_from is None:
        return None
    recorded = {(w.kind, w.payment_year) for w in state.extra_month_windows}
    kinds = [
        a.kind.value
        for a in accruals
        if a.window.start < known_from and (a.kind, a.window.end.year) not in recorded
    ]
    if not kinds:
        return None
    return CalculationIssue(
        code="extra_month_history_unknown",
        capability="base_salary",
        message=(
            f"the ratei of {', '.join(kinds)} count as accruing the months "
            f"before {known_from.isoformat()}, whose absences the state does "
            "not record (an earlier schema or an import without its windows): "
            "import the window with OpeningBalances.extra_month_windows"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="opening_state",
        blocks=False,
    )


def accrual_rules(ctx: RunContext) -> tuple[Rule, ...]:
    """Return the accrual rules whose threshold decided a rateo of the run.

    Returns:
        One entry per distinct rule with a provenance record that counted
        a window with a partly accrued month, then the ERC clause of a run
        that pays the ERC.
    """
    rules: dict[str, Rule] = {}
    for accrual in run_accruals(ctx):
        rule = accrual.rule
        if accrual.partial_months and rule.provenance is not None:
            rules.setdefault(rule.rule, (rule.rule, rule.provenance))
    return tuple(rules.values()) + erc_rules(ctx)
