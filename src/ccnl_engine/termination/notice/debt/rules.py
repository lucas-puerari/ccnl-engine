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

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.event.handlers import EventEffect
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.termination.notice.selection import NOTICE, _issue
from ccnl_engine.termination.notice.workdays import period_months
from ccnl_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.termination.notice.inputs import NoticeIndemnityEvent
    from ccnl_engine.termination.notice.rules import NoticePeriod
    from ccnl_engine.termination.notice.services import NoticeTerms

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


def worker_debt_effect(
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
        does.
    """
    unworked = period.unworked_days(ended)
    if not unworked:
        return EventEffect(
            decisions=[
                _decision(
                    terms, "notice_worked", CalculationStatus.FINAL, Decimal(0), inputs
                )
            ]
        )
    alone = present(terms.rules).worker_debt_without_ratei  # a period has rules
    monthly = terms.monthly if alone else terms.monthly_with_ratei
    pays = period_months(period, terms.week_days)
    amount = money(monthly * pays * unworked / Decimal(period.counted))
    stated = event.withheld_from_worker
    if stated is None:
        return _issue(
            "notice_owed_by_worker",
            "a resignation without just cause and notice: the worker owes "
            f"{amount} for {unworked} unworked days (art. 2118 c.c.); state "
            "NoticeIndemnityEvent.withheld_from_worker, or ended_by_employer when "
            "the employer ended the notice early by its own choice",
            fact="withheld_from_worker",
        )
    inputs |= {
        "unworked_days": str(unworked),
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
        ]
    )
