"""Which clause on the fraction of a month the contract of a worker follows."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

__all__ = ["with_fixed_term_accrual"]


def with_fixed_term_accrual(ccnl: CCNL, contract: object) -> CCNL:
    """Return ``ccnl`` with the clause its fixed-term workers follow.

    Returns:
        For a :class:`FixedTerm` of a CCNL with an
        ``accrual_rule_fixed_term``, a copy whose 13th and 14th count a
        fraction of a month by it, whatever the category; else ``ccnl``.
    """
    clause = ccnl.parameters.accrual_rule_fixed_term
    if clause is None or not isinstance(contract, FixedTerm):
        return ccnl
    parameters = ccnl.parameters.model_copy(
        update={"accrual_rule": clause, "accrual_rule_by_category": {}}
    )
    return ccnl.model_copy(update={"parameters": parameters})
