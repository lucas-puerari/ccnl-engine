"""The ratei an insurer already paid, withheld by the run of the extra month.

INPS and INAIL pay on a base that holds the 13th and the 14th.  Autoscuole
art. 23 D c. 5 (p. 25): "La parte di indennità afferente i ratei di 13a e 14a
mensilità [...] sarà trattenuta dall'azienda all'atto del loro pagamento".
The run of the illness gives that part (``_EventTotals.insurer_ratei``), in
equal shares to the extra months of the CCNL; the window of each keeps it
(:attr:`ExtraMonthWindow.insurer_ratei`) and the run that pays the extra
month, or liquidates it at the end of the employment, withholds it.  The part
of a month whose extra month is already paid is withheld by its own run.

It bears no contributions and is not taxed twice, so it leaves the INPS and
IRPEF bases; the TFR keeps the whole extra month (art. 2120 c. 3 c.c.).
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from ccnl_engine.extra_month.balance.services import calendar_extras
from ccnl_engine.extra_month.schedule.models import ExtraMonthKind
from ccnl_engine.extra_month.services import run_schedule
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.pay_item.facade import AbsenceDeduction
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)
from ccnl_engine.run.models import RunKind
from ccnl_engine.sickness.base.normal.types import CountedIndemnity

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.event.total.handlers import _EventTotals
    from ccnl_engine.extra_month.balance.models import ExtraMonthWindow
    from ccnl_engine.extra_month.schedule.models import ExtraMonthSchedule
    from ccnl_engine.ledger.models import LedgerEntry
    from ccnl_engine.pay_item.facade import PayItem
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.run.models import PayrollRun

__all__ = ["RATEI_UNKNOWN", "WithheldRatei", "recorded_ratei", "withheld_ratei"]

_ZERO = Decimal(0)
#: Kind whose treatment the withholding follows, as the pay of a sick day.
_KIND = "sickness_item"
_EXTRA = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})
#: Notice of an extra month whose insurer part is not known.
RATEI_UNKNOWN = "insurer_ratei_unknown"
_UNKNOWN = CalculationIssue(
    code=RATEI_UNKNOWN,
    message=(
        "The CCNL withholds from this extra month the part of the INPS and "
        "INAIL indemnities for its ratei, and the opening state does not know "
        "that of the months before: nothing is withheld for them. State "
        "ImportedRatei.insurer_ratei in OpeningBalances.extra_month_windows "
        "(0 without a sickness or an injury in the window)."
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="insurer_ratei",
    capability="sickness",
    blocks=False,
)


@dataclass(frozen=True)
class WithheldRatei:
    """What the run withholds, and what it takes out of the totals."""

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    inps: Decimal = _ZERO
    tfr: Decimal = _ZERO
    irpef: Decimal = _ZERO
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` less the amounts withheld, with the decision.

        Returns:
            A copy of ``totals``.
        """
        return replace(
            totals,
            inps_base=totals.inps_base - self.inps,
            tfr_base=totals.tfr_base - self.tfr,
            irpef_base=totals.irpef_base - self.irpef,
            decisions=totals.decisions + self.decisions,
            issues=totals.issues + self.issues,
        )


def _withholds(ccnl: CCNL) -> bool:
    """Return whether the CCNL withholds the ratei an insurer paid.

    Returns:
        ``True`` with the clause on the sickness or on the work injury.
    """
    work = ccnl.work_rules
    if work is None:
        return False
    sick, insured = work.sickness_rules, work.insured_absence
    injury = None if insured is None else insured.injury
    return (
        sick is not None and sick.counted_indemnity is CountedIndemnity.MONTHLY_PAY
    ) or (injury is not None and injury.extra_months_withheld)


def _share(ctx: RunContext, run: PayrollRun, ratei: Decimal) -> Decimal:
    """Return the part of ``ratei`` of one extra month.

    Returns:
        An equal share of the extra months of the CCNL, to the cent.
    """
    extras = calendar_extras(ctx, run.year)
    return money(ratei / len(extras)) if extras else _ZERO


def _window_start(ctx: RunContext, extra: ExtraMonthSchedule, year: int) -> date:
    """Return the first day the window of ``extra`` paid in ``year`` counts.

    Returns:
        Its start, or the hire within it.
    """
    period = ctx.request.employment_period
    schedule = run_schedule(extra.kind, extra.payment_month, extra.max_fraction)
    return schedule.accrual_window(
        year, None if period is None else period.started_on
    ).start


def _before(
    ctx: RunContext, run: PayrollRun, kind: ExtraMonthKind, year: int
) -> Decimal | None:
    """Return the insurer part of the window of ``kind`` before the run.

    Returns:
        That of the opening state; zero for a window that opens in the month
        of the run; ``None`` when not known.
    """
    for window in ctx.request.opening_state.accrual.extra_month_windows:
        if (window.kind, window.payment_year) == (kind, year):
            return window.insurer_ratei
    starts = (
        _window_start(ctx, extra, year)
        for extra in calendar_extras(ctx, run.year)
        if extra.kind is kind
    )
    opens = any(start >= date(run.year, run.month, 1) for start in starts)
    return _ZERO if opens else None


def recorded_ratei(
    ctx: RunContext, windows: tuple[ExtraMonthWindow, ...] | None, ratei: Decimal
) -> tuple[ExtraMonthWindow, ...] | None:
    """Return ``windows`` with the insurer part of their ratei after the run.

    Args:
        ctx: The run.
        windows: The windows it leaves in the state, ``None`` to keep those
            of the opening state.
        ratei: The part of the insurer indemnities of the run for the ratei.

    Returns:
        Each window with the part before the run plus its share of ``ratei``
        when it counts the month; ``None`` stays not known.
    """
    run = ctx.request.run
    if windows is None or run is None:
        return windows
    last = date(run.year, run.month, calendar.monthrange(run.year, run.month)[1])
    recorded = []
    for window in windows:
        part = _before(ctx, run, window.kind, window.payment_year)
        if part is not None and window.through == last:
            part += _share(ctx, run, ratei)
        recorded.append(replace(window, insurer_ratei=part))
    return tuple(recorded)


def _due(ctx: RunContext, ratei: Decimal) -> tuple[Decimal | None, ...]:
    """Return the insurer part of each extra month the run pays or closes.

    Returns:
        For an extra-month run that of its window; for the run of a month
        that of each extra month liquidated, the month included, and the
        share of the month in an extra month already paid.
    """
    run = ctx.request.run
    if run is None:
        return ()
    if run.run_kind in _EXTRA:
        return (_before(ctx, run, ExtraMonthKind(run.run_kind.value), run.year),)
    share = _share(ctx, run, ratei)
    due: list[Decimal | None] = []
    for settled in ctx.settlements:
        if settled.accrued > 0:
            part = _before(ctx, run, settled.kind, settled.window.end.year)
            due.append(None if part is None else part + share)
    closed = ctx.request.opening_state.accrual.competence_runs
    paid = {(r.kind.value, r.year) for r in closed if r.kind in _EXTRA}
    due.extend(
        share
        for extra in calendar_extras(ctx, run.year)
        if run.month <= extra.payment_month and (extra.kind.value, run.year) in paid
    )
    return tuple(due)


def _decision(ctx: RunContext, amount: Decimal) -> CalculationDecision:
    ccnl = ctx.contract.ccnl
    return CalculationDecision(
        capability="sickness",
        status=CalculationStatus.FINAL,
        reason_code="insurer_ratei_withheld",
        rule=f"ccnl/{ccnl.meta.ccnl_id}:work_rules.sickness_rules.counted_indemnity",
        rule_version=str(ctx.fiscal_year),
        amount=-amount,
    )


def withheld_ratei(ctx: RunContext, totals: _EventTotals) -> WithheldRatei:
    """Withhold the insurer part of the extra months the run pays.

    Returns:
        One deduction of the parts known, and a notice when one is not;
        nothing for a CCNL without the clause.
    """
    if not _withholds(ctx.contract.ccnl):
        return WithheldRatei()
    due = _due(ctx, totals.insurer_ratei)
    issues = (_UNKNOWN,) if None in due else ()
    amount = sum((part for part in due if part is not None), _ZERO)
    if not amount:
        return WithheldRatei(issues=issues)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
    treatment = _treatment_from_resolution(resolution)
    item_id = f"insurer_ratei_{ctx.run_id}"
    payment = ctx.contract.tctx.payment
    item = AbsenceDeduction(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=amount,
        absence_days=_ZERO,
        source="ratei of the extra months already in the INPS or INAIL indemnity",
    )
    entry = _make_entry(
        item_id,
        item_id,
        item.kind,
        ctx.cp,
        payment,
        AccountKind.EMPLOYEE_DEDUCTIONS,
        amount,
        policy_id=resolution.policy_id,
    )
    return WithheldRatei(
        items=(item,),
        entries=(entry,),
        inps=amount if treatment.inps else _ZERO,
        tfr=amount if treatment.tfr else _ZERO,
        irpef=amount if treatment.irpef else _ZERO,
        decisions=(_decision(ctx, amount),),
        issues=issues,
    )
