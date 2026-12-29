"""Personal withholdings of one run: the lines, the decisions, the residual.

The run withholds them last, from the net pay its other lines leave
(:mod:`~italian_payroll_engine.personal_withholding.rules`):

- a salary assignment, a delegation and a maintenance order withhold their
  monthly amount on the regular payslip of the month only;
- an advance the employer recovers withholds its installment after them
  (:mod:`~italian_payroll_engine.personal_withholding.advance.rules`);
- the garnishments of a legal fraction apply to the net of every run but an
  adjustment: the extra months and the termination run are pay ("somme
  dovute ... comprese quelle dovute a causa di licenziamento", art. 545
  c. 4 c.p.c.);
- none withholds before its ``starts_on``, nor beyond what is still due.

What each run withholds is added to the amount withheld to date that the
closing state carries, across tax years.  The engine does not withhold on
the TFR: art. 545 c.p.c. extends a garnishment to the indemnities due
because of the dismissal, and art. 55 c. 2 with art. 43 c. 3 DPR 180/1950
(Normattiva page sha256
c45a1b19e7ec90407a5cd06b3e42ffab47e5f734177637b743bd21a6655af57c) retains
the indemnity paid once "fino alla concorrenza dell'intero residuo debito
per cessione", but how these combine on the TFR, a pension fund or
the Fondo Tesoreria is not modelled.  The last run of the employment
reports what each deduction leaves and the TFR it settles, and the state
carries nothing after it.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from itertools import starmap
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import EmployeeWithholdingItem
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution
from italian_payroll_engine.personal_withholding.advance.rules import (
    advance_withheld,
    is_advance,
    settled_whole,
)
from italian_payroll_engine.personal_withholding.inputs import (
    FEATURE,
    INSTALLMENT_KINDS,
)
from italian_payroll_engine.personal_withholding.issue.services import (
    residual_issue,
    unassigned_issue,
)
from italian_payroll_engine.personal_withholding.models import WithheldToDate
from italian_payroll_engine.personal_withholding.rules import DueWithholding, allocate
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.personal_withholding.inputs import PersonalWithholding
    from italian_payroll_engine.personal_withholding.rules import Withheld

__all__ = [
    "PersonalWithholdingPostings",
    "post_personal_withholdings",
]

_ZERO = Decimal(0)
_KIND = "employee_withholding_item"
#: Pay items of the TFR paid: the settlement and an advance on it.
_TFR_KINDS = frozenset({"tfr_settlement_item", "tfr_advance_item"})


@dataclass(frozen=True)
class PersonalWithholdingPostings:
    """Personal withholdings of a run.

    Attributes:
        items: One withholding item per deduction the run withholds.
        entries: Their ``PERSONAL_WITHHOLDINGS`` entries.
        withheld: Amount withheld to date per deduction after the run;
            empty after the last run of the employment.
        decisions: One decision per deduction the run applies.
        issues: One provisional issue per deduction the last run of the
            employment leaves due.
    """

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    withheld: tuple[WithheldToDate, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()


def _base(entries: tuple[LedgerEntry, ...]) -> tuple[Decimal, Decimal]:
    """Return the net pay the limits apply to and the net TFR of the run.

    Returns:
        The net of the run without the TFR paid and its separate tax,
        and that TFR net of the tax.
    """
    tfr = tuple(e for e in entries if e.pay_item_kind in _TFR_KINDS)
    tfr_net = run_net(tfr)
    return run_net(entries) - tfr_net, tfr_net


def _ends(ctx: RunContext) -> bool:
    """Return whether the run holds the pay of the end of the employment.

    Returns:
        ``True`` for the last run and for the run of the month the employment
        ends in, also when the runs before it are not in the opening state.
    """
    return ctx.installment_run.final or ctx.closes_employment


def _applies(ctx: RunContext, withholding: PersonalWithholding) -> bool:
    if withholding.starts_on > ctx.request.payment_date:
        return False
    if settled_whole(withholding, final=_ends(ctx)):
        return True
    if withholding.kind in INSTALLMENT_KINDS:
        return ctx.run_kind is RunKind.REGULAR
    return ctx.run_kind is not RunKind.ADJUSTMENT


def _active(
    ctx: RunContext, residuals: dict[str, Decimal]
) -> list[PersonalWithholding]:
    """Return the deductions the run applies, in the order of notification.

    The advances of the employer come after those of the third parties.

    Returns:
        Those whose ``starts_on`` has come, that the kind of the run
        withholds and that are still due.
    """
    return sorted(
        (
            w
            for w in ctx.request.personal_withholdings
            if _applies(ctx, w) and residuals[w.withholding_id]
        ),
        key=lambda w: (is_advance(w), w.notified_on, w.withholding_id),
    )


def _residuals(ctx: RunContext) -> dict[str, Decimal]:
    carried = {
        w.withholding_id: w.withheld
        for w in ctx.opening.cash.obligations.personal_withholdings
    }
    return {
        w.withholding_id: max(_ZERO, w.total_due - carried.get(w.withholding_id, _ZERO))
        for w in ctx.request.personal_withholdings
    }


def _allocated(
    ctx: RunContext,
    active: list[PersonalWithholding],
    residuals: dict[str, Decimal],
    base: Decimal,
    tfr_net: Decimal,
) -> list[tuple[PersonalWithholding, Withheld]]:
    """Return what the run withholds of each deduction of ``active``.

    Returns:
        The third parties within the legal limits of ``base``, then the
        advances of the employer from the net they leave.
    """
    others = [w for w in active if not is_advance(w)]
    dues = [
        DueWithholding(w.kind, w.installment, residuals[w.withholding_id])
        for w in others
    ]
    year = ctx.request.payment_date.year
    allocated = list(zip(others, allocate(base, dues, year), strict=True))
    left = base - sum((w.amount for _, w in allocated), _ZERO)
    final = _ends(ctx)
    for advance in active[len(others) :]:
        withheld = advance_withheld(
            advance, residuals[advance.withholding_id], left, tfr_net, final=final
        )
        allocated.append((advance, withheld))
        left -= withheld.amount
    return allocated


def _decision(
    ctx: RunContext,
    withholding: PersonalWithholding,
    withheld: Withheld,
    base: Decimal,
    residual: Decimal,
) -> CalculationDecision:
    installment = withholding.installment
    return CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="withheld" if withheld.amount else "nothing_withheld",
        rule=withheld.rule.rule,
        rule_version=str(ctx.request.payment_date.year),
        inputs={
            "withholding_id": withholding.withholding_id,
            "kind": withholding.kind.value,
            "notified_on": withholding.notified_on.isoformat(),
            "net_base": base,
            "legal_limit": withheld.limit,
            "installment": "none" if installment is None else installment,
            "residual_before": residual,
            "residual_after": residual - withheld.amount,
        },
        source=withheld.rule.source,
        amount=withheld.amount,
    )


def _line(
    ctx: RunContext, withholding: PersonalWithholding, amount: Decimal
) -> tuple[PayItem, LedgerEntry]:
    policy_id = _require_resolution(ctx.resolver, _KIND, ctx.policy_context).policy_id
    item_id = f"personal_withholding_{withholding.withholding_id}_{ctx.run_id}"
    payment_date = ctx.request.payment_date
    item = EmployeeWithholdingItem(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment_date,
        quantity=Decimal(1),
        amount=amount,
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        payment_date,
        AccountKind.PERSONAL_WITHHOLDINGS,
        amount,
        policy_id=policy_id,
    )
    return item, entry


def post_personal_withholdings(
    ctx: RunContext, entries: tuple[LedgerEntry, ...]
) -> PersonalWithholdingPostings:
    """Withhold the personal withholdings of the run from its net pay.

    Args:
        ctx: Context of the run.
        entries: Every other ledger entry of the run.

    Returns:
        The lines, decisions and issues of the run, and the amount withheld
        to date per deduction after it.
    """
    stated = ctx.request.personal_withholdings
    carried = {
        w.withholding_id: w.withheld
        for w in ctx.opening.cash.obligations.personal_withholdings
    }
    if not stated and not carried:
        return PersonalWithholdingPostings()
    base, tfr_net = _base(entries)
    residuals = _residuals(ctx)
    active = _active(ctx, residuals)
    final = ctx.installment_run.final
    lines, decisions = [], []
    for withholding, withheld in _allocated(ctx, active, residuals, base, tfr_net):
        key = withholding.withholding_id
        decisions.append(_decision(ctx, withholding, withheld, base, residuals[key]))
        if withheld.amount:
            lines.append(_line(ctx, withholding, withheld.amount))
            residuals[key] -= withheld.amount
            carried[key] = carried.get(key, _ZERO) + withheld.amount
    unassigned = unassigned_issue(active)
    issues = (
        *(() if unassigned is None else (unassigned,)),
        *(
            residual_issue(w, residuals[w.withholding_id], tfr_net)
            for w in stated
            if (_ends(ctx) if is_advance(w) else final) and residuals[w.withholding_id]
        ),
    )
    return PersonalWithholdingPostings(
        items=tuple(item for item, _ in lines),
        entries=tuple(entry for _, entry in lines),
        withheld=()
        if final
        else tuple(starmap(WithheldToDate, sorted(carried.items()))),
        decisions=tuple(decisions),
        issues=issues,
    )
