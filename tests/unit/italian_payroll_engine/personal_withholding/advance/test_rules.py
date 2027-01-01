"""The recovery of an advance of the employer from the net pay.

Turismo art. 172 cc. 3-4: an INAIL advance not refunded is deducted in
installments, and whole from the pay of the end of the employment.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.personal_withholding.advance.rules import (
    advance_withheld,
    is_advance,
    settled_whole,
)
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
)

_ADVANCE = PersonalWithholding(
    "anticipo",
    PersonalWithholdingKind.EMPLOYER_ADVANCE,
    date(2026, 1, 10),
    date(2026, 2, 1),
    Decimal(700),
    Decimal(100),
)
_GARNISHMENT = PersonalWithholding(
    "pignoramento",
    PersonalWithholdingKind.ORDINARY,
    date(2026, 3, 1),
    date(2026, 3, 1),
    Decimal(9000),
)


def test_the_rules_of_the_recovery() -> None:
    """The installment, the residual and the net each cap the amount."""
    due, tfr = Decimal(500), Decimal(50)

    def withheld(left: int, residual: Decimal = due, **end: bool) -> tuple[object, ...]:
        advance = replace(_ADVANCE, whole_at_end=end.get("whole"))
        got = advance_withheld(
            advance, residual, Decimal(left), tfr, final=end.get("final", False)
        )
        return got.amount, got.limit

    assert withheld(1000) == (100, 1000)
    assert withheld(1000, Decimal(30)) == (30, 1000)
    assert withheld(60) == (60, 60)
    assert withheld(-5) == (0, 0)
    assert withheld(1000, final=True) == (100, 1000)
    assert withheld(1000, whole=True) == (100, 1000)
    assert withheld(1000, final=True, whole=True) == (500, 1050)
    assert withheld(100, final=True, whole=True) == (150, 150)
    assert withheld(-90, final=True, whole=True) == (0, 0)


def test_the_kind_and_the_end_of_an_advance() -> None:
    """Only the last run of a stated end settles it, only an advance states it."""
    assert is_advance(_ADVANCE)
    assert not is_advance(_GARNISHMENT)
    whole = replace(_ADVANCE, whole_at_end=True)
    assert settled_whole(whole, final=True)
    assert not settled_whole(whole, final=False)
    assert not settled_whole(_ADVANCE, final=True)
    with pytest.raises(InvalidInputError, match="only to an employer_advance") as err:
        replace(_GARNISHMENT, whole_at_end=False)
    assert err.value.field == "PersonalWithholding.whole_at_end"
    with pytest.raises(InvalidInputError, match="whole_at_end"):
        replace(_ADVANCE, whole_at_end="yes")  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError, match="installment"):
        replace(_ADVANCE, installment=None)
