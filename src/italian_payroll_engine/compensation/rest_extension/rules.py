"""The ratei of a fixed term extended by the rest of its overtime.

Pubblici esercizi art. 127 (CCNL of 8 February 2018, PDF p. 100): the
seasonal worker's overtime may be rested at the term, "che in tal caso deve
intendersi automaticamente prorogato", and "(3) Conseguentemente il calcolo
dei soli ratei di ferie e tredicesima e quattordicesima mensilità terrà conto
dell'intera diversa durata del rapporto e la eventuale frazione di mese darà
luogo alla liquidazione di tanti ventiseiesimi di un dodicesimo [...] per
quante sono le giornate risultanti."

A fixed-term contract whose last day (``EmploymentPeriod.ended_on``) is past
its agreed term (``FixedTerm.term_ends_on``) is so extended: its 13th, 14th
and ferie count a fraction of a month in twenty-sixths.  Read for the worker
(general criterion of 2026-12-06), the clause never pays less than the rule
the CCNL sets for the other workers (cumulated fractions, arts. 135 and
183-184): each item takes the higher of the two counts, the 13th and the
14th over their window, the ferie month by month (the balance keeps only the
days summed).  The permits and the TFR keep their own rules (c. 4).

The clause is for the "lavoratori stagionali in aziende di stagione": the
seasonal fixed term of a seasonal business (:func:`seasonal_worker`).  The
engine is not told why such a contract ran past its term: ended after
``term_ends_on`` it is read as extended by the rest, which pays no less than
the CCNL's own count.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.compensation.accrual_rule.models import (
    ExtraMonthAccrualRule,
)
from italian_payroll_engine.compensation.seasonal.rules import seasonal_worker
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.leave.types import MonthCredit

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["extended", "rests_past_term", "with_rest_extension"]


def extended(contract: object, period: EmploymentPeriod | None) -> bool:
    """Return whether a fixed-term contract ends past its agreed term.

    Returns:
        ``True`` for a ``FixedTerm`` with a stated term and a last day after
        it; ``False`` otherwise.
    """
    if not isinstance(contract, FixedTerm) or contract.term_ends_on is None:
        return False
    ended = None if period is None else period.ended_on
    return ended is not None and ended > contract.term_ends_on


def rests_past_term(ccnl: CCNL, contract: object, options: Mapping[str, str]) -> bool:
    """Return whether the CCNL extends the contract by the rest of the overtime.

    Returns:
        ``True`` when the time supplements carry the clause of the extension
        and the contract is a seasonal one of a seasonal business.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    return (
        supplements is not None
        and supplements.rest_extension_26ths is not None
        and seasonal_worker(ccnl, contract, options)
    )


def with_rest_extension(
    ccnl: CCNL,
    contract: object,
    period: EmploymentPeriod | None,
    options: Mapping[str, str],
) -> CCNL:
    """Return ``ccnl`` with the ratei of a fixed term extended by its rest.

    Returns:
        ``ccnl`` unchanged unless its time supplements carry the clause of
        the extension and the contract, a seasonal one of a seasonal
        business by the employer's ``options``, is extended; then a copy whose 13th
        and 14th and ferie count a fraction of a month by the higher of its
        twenty-sixths and of the days cumulated.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    source = None if supplements is None else supplements.rest_extension_26ths
    if (
        rules is None
        or source is None
        or not extended(contract, period)
        or not seasonal_worker(ccnl, contract, options)
    ):
        return ccnl
    accrual = ExtraMonthAccrualRule(
        comparison=AccrualComparison.WORKING_DAYS_26_OR_CUMULATED,
        provenance=source,
    )
    parameters = ccnl.parameters.model_copy(
        update={"accrual_rule": accrual, "accrual_rule_by_category": {}}
    )
    leave = rules.leave_rules
    if leave is not None and leave.ferie_accrual is not None:
        ferie = leave.ferie_accrual.model_copy(
            update={"month_credit": MonthCredit.TWENTY_SIXTHS_OR_CUMULATED}
        )
        rules = rules.model_copy(
            update={"leave_rules": leave.model_copy(update={"ferie_accrual": ferie})}
        )
    return ccnl.model_copy(update={"parameters": parameters, "work_rules": rules})
