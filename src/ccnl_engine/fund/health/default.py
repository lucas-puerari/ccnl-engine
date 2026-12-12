"""The funds the employer states it pays, and those paid by default.

A fund with an elemento distinto, or one way of a group, is a choice the
employer states (``EmployerProfile.contractual_funds``): left unstated, it
is a missing fact.  A fund ``default_paid`` is posted when the employer
states no funds, with a notice that does not block the run, and only when
named once the employer states them.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from ccnl_engine.fund.health.models import ContractualFund

__all__ = [
    "BY_DEFAULT",
    "CAPABILITY",
    "FACT",
    "IDLE_SHARE",
    "by_default",
    "default_notice",
    "idle_notice",
    "unknown_issue",
]

#: Capability the funds are decided and reported under.
CAPABILITY = "contractual_funds"
#: Public fact the employer states the funds it pays with.
FACT = "contractual_funds"
#: Code of the notice of the funds paid by default.
BY_DEFAULT = "contractual_funds_by_default"
#: Code of the notice of a worker's share not withheld in a month not worked.
IDLE_SHARE = "contractual_fund_share_not_withheld"

_Funds = tuple["ContractualFund", ...]


def by_default(funds: _Funds, stated: frozenset[str] | None) -> _Funds:
    """Return the funds the run pays, less those the employer leaves out.

    Returns:
        ``funds`` when the employer states none; else without the funds
        paid by default the employer does not name.
    """
    if stated is None:
        return funds
    return tuple(f for f in funds if not f.default_paid or f.code in stated)


def default_notice(
    funds: _Funds, stated: frozenset[str] | None
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the funds the run pays by default.

    Returns:
        A provisional, non-blocking notice naming the funds paid by default
        when the employer states no funds; nothing otherwise.
    """
    named = [f.code for f in funds if f.default_paid]
    if stated is not None or not named:
        return ()
    return (
        CalculationIssue(
            code=BY_DEFAULT,
            message=(
                f"the funds {', '.join(named)} are paid by default at the rate "
                "of the CCNL; state EmployerProfile.contractual_funds without "
                "them if the employer pays them otherwise (a provincial Cassa "
                "Edile that collects them in its own rate)"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            fact=FACT,
            capability=CAPABILITY,
            blocks=False,
        ),
    )


def idle_notice(funds: _Funds, idle: bool) -> tuple[CalculationIssue, ...]:
    """Return the notice of the worker's shares a month not worked leaves.

    A health fund is owed for every month of the employment, those of a
    vertical part time not worked included (Fondo Est, FAQ "part time
    verticale": "sia per i mesi di effettivo svolgimento dell'attività
    lavorativa, sia per i mesi non lavorati"); the payslip of such a month
    has no pay to withhold the worker's share from.

    Returns:
        A provisional, non-blocking notice naming the funds whose worker's
        share is not withheld, on a month not worked; nothing otherwise.
    """
    named = [f.code for f in funds if f.employee is not None]
    if not idle or not named:
        return ()
    return (
        CalculationIssue(
            code=IDLE_SHARE,
            message=(
                f"the month is not worked: the funds {', '.join(named)} are "
                "owed by the employer, and the worker's share is not withheld "
                "from a payslip without pay; recover it as agreed with the "
                "worker"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            capability=CAPABILITY,
            blocks=False,
        ),
    )


def unknown_issue(funds: _Funds) -> CalculationIssue:
    """Return the missing fact of the funds the employer chooses.

    Returns:
        The incomplete ``contractual_funds_unknown`` issue naming them.
    """
    names = ", ".join(f.code for f in funds)
    return CalculationIssue(
        code="contractual_funds_unknown",
        message=(
            f"the CCNL owes the funds {names} for this worker, or an elemento "
            "distinto when the employer does not pay them, and the employer "
            "does not state which it pays: nothing is posted; state "
            "EmployerProfile.contractual_funds (an empty set for none)"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=FACT,
        capability=CAPABILITY,
    )
