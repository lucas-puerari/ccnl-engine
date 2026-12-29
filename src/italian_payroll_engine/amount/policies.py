"""Decimal context every amount of the engine is computed in.

A host may lower the precision, change the rounding or the traps of its
thread context for its own reasons.  The facade computes in
:data:`ENGINE_CONTEXT`, and so does every total a result derives when it is
read (:func:`in_engine_context`), so the same request returns and exports
the same cents whatever the caller's ``decimal.getcontext()``.
"""

from __future__ import annotations

import functools
from decimal import (
    ROUND_HALF_EVEN,
    Context,
    DivisionByZero,
    InvalidOperation,
    Overflow,
    localcontext,
)
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Callable

__all__ = ["ENGINE_CONTEXT", "in_engine_context"]

#: The defaults of :mod:`decimal`: 28 digits, half-even rounding, and a
#: trap on every operation that would hide a wrong amount.
ENGINE_CONTEXT: Final = Context(
    prec=28,
    rounding=ROUND_HALF_EVEN,
    traps=[InvalidOperation, DivisionByZero, Overflow],
)


def in_engine_context[**P, R](function: Callable[P, R]) -> Callable[P, R]:
    """Run ``function`` in :data:`ENGINE_CONTEXT`, whatever the caller's.

    For the public totals a result computes when read (a property or a
    method) and the export of a result: they run after the facade has
    left its context.

    Args:
        function: The function to wrap.

    Returns:
        The function, run inside a local copy of :data:`ENGINE_CONTEXT`.
    """

    @functools.wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        with localcontext(ENGINE_CONTEXT):
            return function(*args, **kwargs)

    return wrapper
