"""CNA Art. 8 A (p. 33) and Art. 14 B (p. 36), with Pesaro's component split."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import LodgingHeating, ServiceLodging
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_ID = "edilizia-artigianato-cna/minimi_letter_b_custodians"
_FIRST = "edilizia-artigianato-cna 1 operaio"


def _components(result: PeriodResult) -> tuple[Decimal, Decimal, Decimal]:
    """Check that the former refusal no longer applies.

    Returns:
        The three national hourly elements posted for the period.
    """
    assert all(b.detail != _ID for b in result.assurance.blockers)
    items = {
        i.item_id.replace("2026-03-regular", ""): i.amount for i in result.pay_items
    }
    return (
        items["base_salary_"],
        items["allowance_CONTINGENZA_"],
        items["allowance_EDR_"],
    )


@pytest.mark.parametrize(
    "role",
    ["custode", "fattorino", "guardiano", "inserviente", "portinaio", "usciere"],
)
def test_the_roles_receive_the_letter_b_minimum(role: str) -> None:
    """208 paid hours including a 10-hour holiday: base and EDR at 90%."""
    result = building_payslip(f"{_FIRST} {role}", hours=198, holidays=1)
    assert _components(result) == (
        Decimal("1187.37"),
        Decimal("512.58"),
        Decimal("11.18"),
    )


def test_resident_custodian_has_the_same_contingency() -> None:
    """Only base and EDR are at 80%, even if a different level was stated."""
    result = building_payslip(
        "edilizia-artigianato-cna 2 operaio custode",
        hours=208,
        lodging=ServiceLodging(LodgingHeating.CENTRAL),
    )
    assert _components(result) == (
        Decimal("1055.44"),
        Decimal("512.58"),
        Decimal("9.94"),
    )


@pytest.mark.parametrize("role", ["", " caposquadra"], ids=["none", "other"])
def test_other_workers_keep_the_ordinary_minimum(role: str) -> None:
    """A plain level 1 is paid as level 1."""
    result = building_payslip(f"{_FIRST}{role}", hours=173)
    assert _components(result) == (
        Decimal("1097.30"),
        Decimal("512.58"),
        Decimal("10.33"),
    )
