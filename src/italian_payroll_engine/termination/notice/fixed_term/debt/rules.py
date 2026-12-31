"""The pay left to the term a worker owes for ending the contract early.

Turismo art. 211 (hotels) and art. 262 (open-air) cc. 2-3: "Uguale
indennizzo, ad eccezione del viaggio, spetterà al datore di lavoro in caso di
constatato ingiusto allontanamento da parte del personale, con diritto ad
esso datore di lavoro di trattenersi l'ammontare di tale indennizzo sulle
somme in sue mani di spettanza del dipendente.  Tale diritto permane anche
nel verificarsi dell'ipotesi di licenziamento per colpa del dipendente."

The worker owes it on a resignation without just cause, and on a dismissal
for just cause the caller states as disciplinary
(``EmploymentPeriod.disciplinary_dismissal``): the just cause alone does not
tell whose fault it is.  It is a debt like the one of the notice
(:mod:`~italian_payroll_engine.termination.notice.debt.rules`): the run takes it from
the net pay only when the employer states it withholds it, and no base moves.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice.band.services import NOTICE, _issue
from italian_payroll_engine.termination.notice.debt.rules import WITHHELD
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.fixed_term.models import FixedTermEnd
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["early_end_debt", "fault_notice", "worker_owes"]


def worker_owes(
    rule: FixedTermEnd,
    cause: TerminationCause,
    just_cause: bool | None,
    disciplinary: bool | None,
) -> bool:
    """Return whether the worker owes the pay left to the term.

    Returns:
        ``True`` for a CCNL with the clause, on a resignation without just
        cause or a dismissal for just cause stated as disciplinary.
    """
    if rule.worker_owes is None:
        return False
    if cause is TerminationCause.RESIGNATION:
        return just_cause is False
    return (
        cause is TerminationCause.DISMISSAL
        and just_cause is True
        and disciplinary is True
    )


def fault_notice(rule: FixedTermEnd, terms: NoticeTerms) -> CalculationIssue | None:
    """Return the notice of a dismissal that may be for the worker's fault.

    Returns:
        A provisional notice naming ``disciplinary_dismissal``, which does
        not block, on a dismissal for just cause with neither that fact nor a
        ground stated, for a CCNL with the clause; else ``None``.
    """
    if (
        rule.worker_owes is None
        or terms.ended_by is not TerminationCause.DISMISSAL
        or terms.just_cause is not True
        or terms.disciplinary is not None
        or terms.ground is not None
    ):
        return None
    return CalculationIssue(
        code="fixed_term_end_fault_unstated",
        capability=NOTICE,
        message=(
            "the CCNL makes a worker dismissed for his own fault before the term "
            "owe the pay left to it: no debt is computed; state "
            "EmploymentPeriod.disciplinary_dismissal"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.FACT,
        fact="disciplinary_dismissal",
        blocks=False,
    )


def early_end_debt(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    rule: FixedTermEnd,
    amount: Decimal,
    inputs: dict[str, Decimal | str],
) -> EventEffect:
    """Return the effect of the pay left to the term the worker owes.

    Returns:
        An incomplete issue when the employer does not state whether it
        withholds it; a nil final decision when it does not; a provisional
        decision of the amount the run withholds from the net pay when it
        does.
    """
    withheld = event.withheld_from_worker
    if withheld is None:
        return _issue(
            "fixed_term_end_owed_by_worker",
            f"the worker owes {amount}, the pay left to the term of the "
            "contract; state NoticeIndemnityEvent.withheld_from_worker",
            fact="withheld_from_worker",
        )
    decision = CalculationDecision(
        capability=NOTICE,
        status=(CalculationStatus.PROVISIONAL if withheld else CalculationStatus.FINAL),
        reason_code=WITHHELD if withheld else "fixed_term_end_not_withheld",
        rule=f"{terms.rule}.fixed_term_end.worker_owes",
        rule_version=terms.rule_version,
        inputs=inputs | {"owed_by_worker": amount},
        source=present(rule.worker_owes).location,
        amount=amount if withheld else Decimal(0),
    )
    return EventEffect(decisions=[decision])
