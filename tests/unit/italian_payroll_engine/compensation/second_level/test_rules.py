"""Second-level elements through a run of Commercio Confcommercio, 4th level.

A company agreement of 50 EUR a month is paid as a fixed allowance of the
level: it enters the gross, the TFR base and the extra months, and the run
records one decision under ``company_supplement``.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
    InvalidInputError,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.second_level.rules import (
    second_level_decisions,
)
from italian_payroll_engine.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
_COMPANY = SecondLevelElement(
    "premio_presenza", Decimal(50), SecondLevelAgreement.COMPANY, date(2026, 1, 1)
)


@pytest.mark.parametrize(("level", "expected"), [("4", (Decimal(50),)), ("5", ())])
def test_a_declared_level_can_qualify_without_a_chain_allowance(
    level: str, expected: tuple[Decimal, ...]
) -> None:
    """The level opens the €50 decision on its first effective day."""
    element = replace(_COMPANY, levels=("4",))
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(tctx=SimpleNamespace(pay=element.valid_from)),
            regular_chain=MonthlyPayChain(Decimal(1000), Decimal(0), ()),
            request=SimpleNamespace(
                level_code=level,
                employer=SimpleNamespace(second_level_elements=(element,)),
            ),
        ),
    )

    assert tuple(d.amount for d in second_level_decisions(ctx)) == expected


def test_two_elements_with_one_code_are_rejected() -> None:
    """The code names the earning: it is unique within the employer."""
    with pytest.raises(InvalidInputError, match="share a code"):
        EmployerProfile(
            headcount=Headcount(1), second_level_elements=(_COMPANY, _COMPANY)
        )
