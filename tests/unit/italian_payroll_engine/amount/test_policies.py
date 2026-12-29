"""Tests for the decimal context every amount is computed in."""

from __future__ import annotations

from decimal import (
    ROUND_DOWN,
    ROUND_HALF_EVEN,
    Context,
    Decimal,
    DivisionByZero,
    Inexact,
    InvalidOperation,
    Overflow,
    getcontext,
    localcontext,
)
from operator import truediv

import pytest

from italian_payroll_engine.amount.policies import ENGINE_CONTEXT, in_engine_context


def test_engine_context_is_the_decimal_default() -> None:
    """28 digits, half-even, and traps on invalid, division by zero, overflow."""
    assert ENGINE_CONTEXT.prec == 28
    assert ENGINE_CONTEXT.rounding == ROUND_HALF_EVEN
    trapped = {signal for signal, on in ENGINE_CONTEXT.traps.items() if on}
    assert trapped == {InvalidOperation, DivisionByZero, Overflow}


def _third(value: Decimal, *, plus: Decimal = Decimal(0)) -> Decimal:
    """Divide by three, add ``plus``.

    Returns:
        The sum.
    """
    return value / 3 + plus


def test_wrapped_function_runs_in_the_engine_context() -> None:
    """A 5-digit, round-down, Inexact-trapping caller changes no digit."""
    wrapped = in_engine_context(_third)
    with localcontext(Context(prec=5, rounding=ROUND_DOWN, traps=[Inexact])):
        third = wrapped(Decimal(2), plus=Decimal(1))
        assert getcontext().prec == 5
        assert getcontext().rounding == ROUND_DOWN
    assert third == Decimal("1.666666666666666666666666667")


def test_wrapped_function_keeps_its_name_and_docstring() -> None:
    """The wrapper is transparent to introspection and the docs."""
    wrapped = in_engine_context(_third)
    assert wrapped.__name__ == "_third"
    assert wrapped.__doc__ == _third.__doc__
    assert wrapped.__wrapped__ is _third  # type: ignore[attr-defined]


def test_wrapped_function_keeps_the_engine_traps() -> None:
    """A division by zero still raises under a caller that traps nothing."""
    wrapped = in_engine_context(truediv)
    with localcontext(Context(traps=[])):
        assert truediv(Decimal(1), Decimal(0)) == Decimal("Infinity")
        with pytest.raises(DivisionByZero):
            wrapped(Decimal(1), Decimal(0))
