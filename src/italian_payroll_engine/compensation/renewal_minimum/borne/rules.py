"""The part of the renewal increment inside the pay the employer bears.

Agenzia delle Entrate circ. 2/E of 24 February 2026 (par. 1) puts under the
5% "le assenze, per la sola parte integrata dal datore di lavoro, che danno
diritto alla conservazione del posto di lavoro (malattia,
maternità/paternità, infortunio)".  A month with absences deducts their days
from the pay, the increment included; what the employer pays for them (its
top-up, the waiting days) gives back its share, and the indemnity of INPS or
INAIL, advanced or not, gives none.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.renewal_minimum.rules import substitute_tax
from italian_payroll_engine.pay_item.facade import (
    AbsenceDeduction,
    AbsenceIntegrationItem,
    SicknessItem,
)
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.renewal_minimum.rules import (
        RenewalMinimumAssessment,
    )
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.regime.models import PreferentialTaxRegime

__all__ = ["borne_increment", "top_up", "topped_up_increment", "with_taxed"]

_ZERO = Decimal(0)


def borne_increment(
    increment: Decimal, pay: Decimal, items: tuple[PayItem, ...]
) -> Decimal:
    """Return the part of ``increment`` inside the pay the employer bears.

    No text says which euros of a top-up hold the increment, so it is spread
    evenly: a top-up of a fifth of the pay of a day carries a fifth of the
    increment of that day.

    Args:
        increment: The increment inside the whole pay of the run.
        pay: The pay of the run the absences reduce.
        items: The items of the absences of the run.

    Returns:
        The increment in the proportion of the pay left by the absences, the
        employer pay for them included, to the cent; the whole of it when
        they take nothing away.
    """
    lost = _deducted(items) - top_up(items)
    if lost <= _ZERO:
        return increment
    return money(increment * max(pay - lost, _ZERO) / pay)


def topped_up_increment(
    worked: Decimal,
    items: tuple[PayItem, ...],
    pay: Decimal,
    increment: Decimal,
    month: Decimal,
) -> Decimal:
    """Return the increment the employer bears for a worker paid by the hour.

    The run pays the hours worked and deducts no day of an absence, so what
    the employer pays for it comes on top.  It is computed on the monthly pay
    and carries the increment in the proportion of that pay.

    Args:
        worked: The increment inside the hours worked.
        items: The items of the absences of the run.
        pay: The pay of the hours worked.
        increment: The increment inside a whole month.
        month: The pay of a whole month.

    Returns:
        The two parts together, each to the cent.
    """
    others = tuple(i for i in items if isinstance(i, AbsenceDeduction))
    kept = borne_increment(worked, pay, others) if worked else _ZERO
    return kept + money(increment * top_up(items) / month)


def top_up(items: tuple[PayItem, ...]) -> Decimal:
    """Return what the employer pays for the absences of ``items``.

    Returns:
        The top-ups and the waiting days.
    """
    paid = (AbsenceIntegrationItem, SicknessItem)
    return sum((i.amount for i in items if isinstance(i, paid)), _ZERO)


def _deducted(items: tuple[PayItem, ...]) -> Decimal:
    deductions = (i.amount for i in items if isinstance(i, AbsenceDeduction))
    return sum(deductions, _ZERO)


def with_taxed(
    assessment: RenewalMinimumAssessment,
    taxed: Decimal,
    regime: PreferentialTaxRegime,
) -> RenewalMinimumAssessment:
    """Return ``assessment`` with the tax on the increment the employer bears.

    The ``increment`` of the decision stays the one of the whole pay; its
    ``eligible_amount`` is what the run taxes.

    Returns:
        A copy that taxes ``taxed``.
    """
    decision = replace(
        assessment.decision,
        inputs={**assessment.decision.inputs, "eligible_amount": taxed},
        amount=substitute_tax(regime, taxed),
    )
    return replace(assessment, decision=decision, taxed_increment=taxed)
