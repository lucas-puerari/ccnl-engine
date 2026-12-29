"""The ratei an insurer already paid, withheld by the run of the extra month.

INPS and INAIL pay on a base that holds the 13th and the 14th.  Autoscuole
art. 23 D c. 5 (p. 25): "La parte di indennità afferente i ratei di 13a e 14a
mensilità [...] sarà trattenuta dall'azienda all'atto del loro pagamento".
Tessile art. 95, nota a verbale n. 1, says the same of the maternity: the
quotas of the 13th "sono invece a carico dell'INPS".
The run of the illness or of the leave gives that part
(``_EventTotals.insurer_ratei``), in equal shares to the extra months of the
CCNL; the window of each keeps it (:attr:`ExtraMonthWindow.insurer_ratei`) and
the run that pays the extra month, or liquidates it at the end of the
employment, withholds it.  The part of a month whose extra month is already
paid is withheld by its own run.

It bears no contributions and is not taxed twice, so it leaves the INPS and
IRPEF bases; the TFR keeps the whole extra month (art. 2120 c. 3 c.c.).
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.extra_month.balance.services import calendar_extras
from italian_payroll_engine.extra_month.insurer.results import (
    WithheldRatei,
    withholding,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import run_schedule
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.sickness.base.normal.types import CountedIndemnity

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.run.models import PayrollRun

__all__ = [
    "RATEI_UNKNOWN",
    "recorded_ratei",
    "withheld_ratei",
]

_ZERO = Decimal(0)
_EXTRA = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})
#: Notice of an extra month whose insurer part is not known.
RATEI_UNKNOWN = "insurer_ratei_unknown"
_UNKNOWN = CalculationIssue(
    code=RATEI_UNKNOWN,
    message=(
        "The CCNL withholds from this extra month the part of the INPS and "
        "INAIL indemnities for its ratei, and the opening state does not know "
        "that of the months before: nothing is withheld for them. It does not "
        "matter without a sickness, an injury or a maternity leave in those "
        "months; else state "
        "ImportedRatei.insurer_ratei in OpeningBalances.extra_month_windows."
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="insurer_ratei",
    capability="sickness",
    blocks=False,
)


def _clause(ccnl: CCNL) -> str | None:
    """Return the path of the clause that withholds the ratei an insurer paid.

    Returns:
        That on the sickness, else on the work injury or the maternity leave;
        ``None`` for a CCNL without one.
    """
    work = ccnl.work_rules
    if work is None:
        return None
    sick, insured = work.sickness_rules, work.insured_absence
    if sick is not None and sick.counted_indemnity is CountedIndemnity.MONTHLY_PAY:
        return "work_rules.sickness_rules.counted_indemnity"
    for name in () if insured is None else ("injury", "maternity"):
        rules = getattr(insured, name)
        if rules is not None and rules.extra_months_withheld:
            return f"work_rules.insured_absence.{name}.extra_months_withheld"
    return None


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


def withheld_ratei(ctx: RunContext, totals: _EventTotals) -> WithheldRatei:
    """Withhold the insurer part of the extra months the run pays.

    Returns:
        One deduction of the parts known, and a notice when one is not;
        nothing for a CCNL without the clause.
    """
    clause = _clause(ctx.contract.ccnl)
    if clause is None:
        return WithheldRatei()
    due = _due(ctx, totals.insurer_ratei)
    issues = (_UNKNOWN,) if None in due else ()
    amount = sum((part for part in due if part is not None), _ZERO)
    if not amount:
        return WithheldRatei(issues=issues)
    withheld = withholding(
        ctx,
        "insurer_ratei",
        amount,
        "ratei of the extra months already in the INPS or INAIL indemnity",
        clause,
    )
    return replace(withheld, issues=issues)
