"""What a case on a payslip of another payroll program must state and match."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from scripts.provenance.reference_case.check import verification_errors
from scripts.provenance.reference_case.generated import compare, is_generated
from tests.integration.scripts.provenance.reference_case.payslip import generated_case

if TYPE_CHECKING:
    from collections.abc import Callable

_SAME = {
    "period_gross": Decimal("1000.00"),
    "employee_contributions": Decimal("90.00"),
    "period_tax": Decimal("100.00"),
    "period_net": Decimal("798.50"),
    "tfr_accrual": Decimal("70.00"),
}


def test_a_complete_case_is_valid() -> None:
    """The typed totals, the computed ones and the difference are all stated."""
    assert verification_errors(generated_case()) == []


def _source(**change: object) -> Callable[[dict[str, Any]], None]:
    return lambda case: case["source"].update(change)


def _net(**change: object) -> Callable[[dict[str, Any]], None]:
    return lambda case: case["differences"]["period_net"].update(change)


def _cause(**change: object) -> Callable[[dict[str, Any]], None]:
    return lambda case: case["differences"]["period_net"]["causes"][0].update(change)


def _top(**change: object) -> Callable[[dict[str, Any]], None]:
    return lambda case: case.update(change)


def _without_tfr(case: dict[str, Any]) -> None:
    case["axes"].remove("tfr")
    case["source"]["computed"].remove("tfr")
    del case["expected"]["tfr_accrual"]


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        (_source(program=" "), "a generated payslip requires source.program"),
        (_source(version=None), "a generated payslip requires source.version"),
        (_source(tables_dated="January"), "source.tables_dated as an ISO date"),
        (_source(tables_dated=None), "source.tables_dated as an ISO date"),
        (_source(sha256="abc"), "source.sha256 of the saved payslip"),
        (_source(data="real"), "source.data 'fictitious'"),
        (_without_tfr, "a generated payslip must compare tfr"),
        (_source(entered=["gross"]), "'employee_contributions' must be once"),
        (_source(entered="gross"), "'gross' must be once"),
        (
            _source(entered=["gross", "employee_contributions", "tax"]),
            "'tax' must be once",
        ),
        (
            _source(
                entered=["gross", "employee_contributions", "tax"],
                computed=["net", "tfr"],
            ),
            "the program must compute 'tax'",
        ),
        (
            _source(computed=["tax", "net", "tfr", "employer_cost"]),
            "'employer_cost' of source.entered or source.computed is not in 'axes'",
        ),
        (_top(tolerance="0.06"), "at most 0.05"),
        (_top(differences=[]), "must be objects"),
        (
            _top(differences={"base_salary": {"engine": "1.00"}}),
            "'base_salary' requires the amounts of engine and payslip",
        ),
        (_top(differences={"period_net": 1}), "requires the amounts"),
        (_net(engine="n/a"), "requires the amounts"),
        (_net(engine="810.01"), "within the tolerance: remove it"),
        (_net(causes=None), "explain 0, the difference is -11.50"),
        (_net(causes=["a holiday"]), "a cause of 'period_net' requires 'amount'"),
        (_cause(amount="-0.40"), "explain -11.44, the difference is -11.50"),
        (_cause(quote=""), "a cause of 'period_net' requires 'quote'"),
        (_cause(document=None), "a cause of 'period_net' requires 'document'"),
        (_cause(page=None), "a cause of 'period_net' requires 'page'"),
        (_cause(explanation=None), "requires 'explanation'"),
        (_top(verification="source_linked"), "makes a 'verified' case"),
    ],
)
def test_an_incomplete_case_is_refused(
    change: Callable[[dict[str, Any]], None], reason: str
) -> None:
    """Each fact the evidence rests on is required, each amount explained."""
    case = generated_case()
    change(case)

    errors = verification_errors(case)

    assert any(reason in error for error in errors), errors


def test_a_real_payslip_keeps_its_name() -> None:
    """Only the kind of its own marks a generated payslip."""
    case = generated_case()
    assert is_generated(case)
    case["source"]["kind"] = "observed_payslip"
    assert not is_generated(case)
    assert not is_generated({"source": "CCNL"})


def test_the_engine_matches_within_the_tolerance() -> None:
    """A cent of rounding holds; the explained net equals the recorded one."""
    assert compare(generated_case(), _SAME) == []
    near = _SAME | {"tfr_accrual": Decimal("70.01")}
    assert compare(generated_case(), near) == []


def test_a_difference_nobody_stated_is_reported() -> None:
    """Two cents beyond the payslip, on a value with no difference, fail."""
    engine = _SAME | {"tfr_accrual": Decimal("70.02")}

    assert compare(generated_case(), engine) == [
        "tfr_accrual: the engine gives 70.02, the payslip shows 70.00"
    ]


def test_an_explained_value_that_moves_is_reported() -> None:
    """The explanation covers the recorded engine amount, to the cent."""
    engine = _SAME | {"period_net": Decimal("798.51")}

    assert compare(generated_case(), engine) == [
        "period_net: the engine gives 798.51, the case records 798.50"
    ]
