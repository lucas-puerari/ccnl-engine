"""The indemnity a worker who resigns without notice owes the employer.

A resignation without just cause owes the notice of the CCNL band to the
employer; the days of it the worker did not work are owed as an indemnity
of the same measure as the one the employer pays in place of a notice
(art. 2118 c. 2 c.c.): the monthly pays of the band on the monthly pay of
art. 2121 c.c., in the share of its days left.  A CCNL may leave the ratei
of the extra months out of the debt alone
(:attr:`.NoticeRules.worker_debt_without_ratei`).  The employer states
whether it withholds it from the final pay
(``NoticeIndemnityEvent.withheld_from_worker``).

No INPS or Agenzia delle Entrate text rules on the sum withheld.  The
secondary sources (Ordine dei Consulenti del Lavoro di Milano, "Il
preavviso", July 2023) read it as a debt of the worker recovered from the
net pay: it lowers neither the INPS base nor the IRPEF taxable income of
the run, and the TFR accrued is unchanged (art. 2120 c.c.).  The decision
is therefore provisional, a maintainer choice of 2026-12-17.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.termination.notice.band.services import (
    NOTICE,
    _issue,
    schedule_issue,
)
from italian_payroll_engine.termination.notice.protection.rules import (
    halved_housed_notice,
)
from italian_payroll_engine.termination.notice.resignation.rules import (
    resignation_period,
)
from italian_payroll_engine.termination.notice.week.pay.rules import pay_basis
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.rules import NoticePeriod
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["WITHHELD", "worker_debt_effect"]

#: Reason of the decision whose amount the run withholds from the net pay.
WITHHELD = "notice_withheld_from_worker"


def _decision(
    terms: NoticeTerms,
    reason: str,
    status: CalculationStatus,
    amount: Decimal,
    inputs: dict[str, Decimal | str],
) -> CalculationDecision:
    return CalculationDecision(
        capability=NOTICE,
        status=status,
        reason_code=reason,
        rule=terms.rule,
        rule_version=terms.rule_version,
        inputs=inputs,
        source=terms.source,
        amount=amount,
    )


def _owed(
    terms: NoticeTerms, period: NoticePeriod, ended: date
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    """Return what the unworked portion of ``period`` is worth.

    Returns:
        The amount, the monthly pay it is measured on and the monthly pays
        of the whole notice, and the units of notice left.
    """
    alone = present(terms.rules).worker_debt_without_ratei  # a period has rules
    monthly = terms.monthly if alone else terms.monthly_with_ratei
    pays, unworked, total = pay_basis(period, terms, ended)
    amount = money(monthly * pays * unworked / total if unworked else Decimal(0))
    return amount, monthly, pays, unworked


def _housed_issue(
    event: NoticeIndemnityEvent, terms: NoticeTerms, ended: date, amount: Decimal
) -> list[CalculationIssue]:
    """Return the notice of a housed worker's debt the clause leaves open.

    Lavoro domestico art. 40: c. 1 halves "i suddetti termini" on a
    resignation, c. 3 then sets those of a housed worker and says nothing of
    it.  The run withholds them whole, the reading that costs the worker more.

    Returns:
        A notice that does not block, with the amount of the other reading;
        nothing for a worker without the terms of a dwelling.
    """
    rules = halved_housed_notice(present(terms.rules))
    if rules is None:
        return []
    halved = present(resignation_period(event, replace(terms, rules=rules)))
    other, _, _, _ = _owed(terms, halved, ended)
    return [
        CalculationIssue(
            code="notice_housed_resignation_reading",
            capability=NOTICE,
            message=(
                f"{amount} is withheld for the whole notice of a worker with a "
                "dwelling of the employer who resigns: the CCNL does not say "
                "whether the halving of the other resignations reaches this "
                f"notice; halved, the worker would owe {other}"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            blocks=False,
        )
    ]


def _suspension_issues(
    event: NoticeIndemnityEvent, terms: NoticeTerms, period: NoticePeriod, ended: date
) -> list[CalculationIssue]:
    """Return the notice of absences a clause may suspend a resignation's notice for.

    Confapi art. 75: "le giornate di mancata prestazione determinano la
    sospensione del periodo di preavviso", of both parties, where art. 55
    names the dismissal alone for the sickness.  The run counts the notice of
    a resignation without the suspension, the reading that costs the worker
    less.

    Returns:
        A notice that does not block, with the debt of the other reading;
        nothing when the absences leave the same days unworked.
    """
    read = replace(terms, absences=terms.open_absences)
    other = present(resignation_period(event, read))
    if other.unworked_days(ended) <= period.unworked_days(ended):
        return []
    amount, _, _, _ = _owed(terms, period, ended)
    more, _, _, _ = _owed(terms, other, ended)
    return [
        CalculationIssue(
            code="notice_resignation_suspension_reading",
            capability=NOTICE,
            message=(
                "the CCNL says that days not worked suspend the notice, without "
                "saying that it is of a dismissal alone: read for a resignation "
                f"too, the worker would owe {more} for "
                f"{other.unworked_days(ended)} unworked days. The amounts shown do "
                f"not suspend it: {amount} for {period.unworked_days(ended)} days"
            ),
            status=CalculationStatus.PROVISIONAL,
            source=terms.source,
            cause=IssueCause.RULE,
            blocks=False,
        )
    ]


def _debt_effect(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    inputs: dict[str, Decimal | str],
    period: NoticePeriod,
    ended: date,
) -> EventEffect:
    """Return the effect of the notice a resigning worker did not work.

    Returns:
        Worked in full, a nil decision.  Otherwise the indemnity owed: an
        incomplete issue when the employer does not state whether it
        withholds it, a nil final decision when it does not, a provisional
        decision of the amount the run withholds from the net pay when it
        does, with the notice of :func:`_housed_issue`.
    """
    amount, monthly, pays, unworked = _owed(terms, period, ended)
    if not unworked:
        return EventEffect(
            decisions=[
                _decision(
                    terms, "notice_worked", CalculationStatus.FINAL, Decimal(0), inputs
                )
            ]
        )
    if period.band.scheduled_hours:
        inputs["unworked_hours"] = unworked
    days = period.unworked_days(ended)
    stated = event.withheld_from_worker
    if stated is None:
        return _issue(
            "notice_owed_by_worker",
            "a resignation without just cause and notice: the worker owes "
            f"{amount} for {days} unworked days (art. 2118 c.c.); state "
            "NoticeIndemnityEvent.withheld_from_worker, or ended_by_employer when "
            "the employer ended the notice early by its own choice",
            fact="withheld_from_worker",
        )
    inputs |= {
        "unworked_days": str(days),
        "indemnity_months": pays,
        "monthly_pay": monthly,
        "owed_by_worker": amount,
    }
    if not stated:
        return EventEffect(
            decisions=[
                _decision(
                    terms,
                    "notice_not_withheld",
                    CalculationStatus.FINAL,
                    Decimal(0),
                    inputs,
                )
            ]
        )
    return EventEffect(
        decisions=[
            _decision(terms, WITHHELD, CalculationStatus.PROVISIONAL, amount, inputs)
        ],
        issues=_housed_issue(event, terms, ended, amount),
    )


def worker_debt_effect(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    inputs: dict[str, Decimal | str],
    period: NoticePeriod,
    ended: date,
) -> EventEffect:
    """Return the effect of a resignation with a notice.

    Returns:
        The effect of the days not worked (:func:`_debt_effect`), with the
        notice of :func:`_suspension_issues`.
    """
    missing = schedule_issue(period.band, terms)
    if missing is not None:
        return missing
    effect = _debt_effect(event, terms, inputs, period, ended)
    reading = _suspension_issues(event, terms, period, ended)
    return replace(effect, issues=[*effect.issues, *reading])
