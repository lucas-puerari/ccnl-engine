"""The elements a contractual-minimum fund base counts beside the minimum."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.fund.models import EmployerFund

__all__ = ["minimum_extra"]

_ZERO = Decimal(0)


def minimum_extra(chain: MonthlyPayChain, fund: EmployerFund) -> Decimal:
    """Return the pay a ``CONTRACTUAL_MINIMUM`` base adds to the minimum.

    The allowances ``fund.minimum_allowances`` names, the individual
    elements of the worker when ``fund.minimum_individual`` (Logistica art.
    50: the superminimi) and the seniority increments when
    ``fund.minimum_seniority``, at the amounts the run pays.

    Returns:
        The sum of those elements in the chain of the run.
    """
    named = fund.minimum_allowances
    extra = sum(
        (
            value
            for allowance, value in chain.allowances
            if allowance.code in named
            or (fund.minimum_individual and allowance.individual)
        ),
        _ZERO,
    )
    return extra + (chain.seniority if fund.minimum_seniority else _ZERO)
