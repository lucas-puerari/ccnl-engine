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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.second_level.rules import (
    second_level_decisions,
    with_second_level_elements,
)
from italian_payroll_engine.decision.models import CalculationStatus, DecisionOrigin
from italian_payroll_engine.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from tests.unit.italian_payroll_engine.builders import run_context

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


@pytest.mark.parametrize(
    ("listed_levels", "included"),
    [(("4",), True), (("5",), True), (("3",), False)],
    ids=["destination", "paid-level", "neither"],
)
def test_paid_level_receives_elements_for_either_apprentice_level(
    listed_levels: tuple[str, ...], included: bool
) -> None:
    """The level 5 pay chain can take an element for destination level 4 or level 5."""
    ccnl = load_ccnl("commercio-confcommercio")
    element = replace(_COMPANY, levels=listed_levels)

    updated = with_second_level_elements(ccnl, "4", (element,), element.valid_from)

    allowances = updated.level_by_code("5").fixed_allowances
    assert any(a.code == element.code for a in allowances) is included


@pytest.mark.parametrize(("extra_months", "payments"), [(False, 12), (True, None)])
def test_extra_months_clause_sets_the_allowance_payment_limit(
    extra_months: bool, payments: int | None
) -> None:
    """Opting out limits payment to the 12 ordinary months; otherwise use the CCNL."""
    ccnl = load_ccnl("commercio-confcommercio")
    element = replace(_COMPANY, extra_months=extra_months)

    updated = with_second_level_elements(ccnl, "4", (element,), element.valid_from)

    (allowance,) = [
        a for a in updated.level_by_code("4").fixed_allowances if a.code == element.code
    ]
    assert allowance.months_per_year == payments


@pytest.mark.parametrize(
    ("levels", "recorded_levels"), [((), "all"), (("4", "5"), "4,5")]
)
def test_decision_records_the_employers_agreement_terms(
    levels: tuple[str, ...], recorded_levels: str
) -> None:
    """The €50 amount is final and traceable to the request, not the CCNL tables."""
    expected_inputs = {
        "fields": "monthly",
        "monthly": "50",
        "element": "premio_presenza",
        "valid_from": "2026-01-01",
        "levels": recorded_levels,
    }
    ctx = run_context(
        "commercio-confcommercio",
        "4",
        employer=EmployerProfile(
            headcount=Headcount(1),
            second_level_elements=(replace(_COMPANY, levels=levels),),
        ),
    )

    (decision,) = second_level_decisions(ctx)

    assert decision.status is CalculationStatus.FINAL
    assert decision.origin is DecisionOrigin.CALLER_SUPPLIED
    assert decision.rule_version == "request"
    assert decision.inputs == expected_inputs


def test_two_elements_with_one_code_are_rejected() -> None:
    """The code names the earning: it is unique within the employer."""
    with pytest.raises(InvalidInputError, match="share a code"):
        EmployerProfile(
            headcount=Headcount(1), second_level_elements=(_COMPANY, _COMPANY)
        )
