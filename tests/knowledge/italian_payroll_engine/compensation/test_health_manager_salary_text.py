"""Monthly rates from arts. 11, 15 and 16 of the Area Sanità renewal."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent

_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"


@pytest.mark.parametrize(
    ("agreement", "roles", "allowance", "expected"),
    [
        pytest.param(
            _MEDICAL,
            {"direttore_sc"},
            "IND_DIREZIONE_STRUTTURA_COMPLESSA",
            "858.23",
            id=f"{_MEDICAL}-director",
        ),
        pytest.param(
            _HEALTH,
            {"direttore_sc"},
            "IND_DIREZIONE_STRUTTURA_COMPLESSA",
            "858.23",
            id=f"{_HEALTH}-director",
        ),
        pytest.param(
            _MEDICAL,
            set(),
            "SPECIFICITA_MEDICO_VETERINARIA",
            "728.15",
            id=f"{_MEDICAL}-specificity",
        ),
        pytest.param(
            _MEDICAL,
            {"ex_secondo_livello"},
            "SPECIFICITA_EX_SECONDO_LIVELLO",
            "1015.57",
            id=f"{_MEDICAL}-former-ii",
        ),
        pytest.param(
            _HEALTH,
            set(),
            "SPECIFICITA_SANITARIA",
            "124.19",
            id=f"{_HEALTH}-specificity",
        ),
    ],
)
def test_monthly_salary_and_allowance(
    agreement: str,
    roles: set[str],
    allowance: str,
    expected: str,
) -> None:
    """50,005.77 / 13 = 3,846.60 in March 2026.

    Art. 16: 11,157 / 13 = 858.23. Art. 15: 9,466 / 13 = 728.15,
    13,202.42 / 13 = 1,015.57, and 1,614.46 / 13 = 124.19.
    """
    run = PayrollRun.regular(2026, 3)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=agreement,
                level_code="DIRIGENTE",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), None),
                pension_fund=NoPensionFund(),
                roles=frozenset(roles),
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
        )
    )
    items = {item.item_id: item.amount for item in result.pay_items}
    assert items["base_salary_2026-03-regular"] == Decimal("3846.60")
    assert items[f"allowance_{allowance}_2026-03-regular"] == Decimal(expected)
    if allowance == "SPECIFICITA_EX_SECONDO_LIVELLO":
        assert "allowance_SPECIFICITA_MEDICO_VETERINARIA_2026-03-regular" not in items


@pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran")
def test_ordinary_medical_specificity_changes_in_january() -> None:
    """The signed rates before 2026 can be priced without unavailable tax data.

    Art. 90bis: 8,476.34 / 13 = 652.03 in March 2021. Art. 65:
    9,162.22 / 13 = 704.79 through the last day of December 2024.
    Art. 15: 9,466 / 13 = 728.15 from the following year.
    """
    level = load_ccnl(_MEDICAL).level_by_code("DIRIGENTE")
    rate = next(
        a.monthly
        for a in level.fixed_allowances
        if a.code == "SPECIFICITA_MEDICO_VETERINARIA"
    )
    assert rate.value_at(date(2021, 3, 1)) == Decimal("652.03")
    assert rate.value_at(date(2024, 12, 31)) == Decimal("704.79")
    assert rate.value_at(date(2025, 1, 1)) == Decimal("728.15")


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_ordinary_salary_2020_and_2021(agreement: str) -> None:
    """Art. 85(3): 45,260.77 / 13 = 3,481.60, before retroactive increases.

    Art. 61: add 129 in 2020 (3,610.60) and 135 in 2021 (3,616.60).
    """
    rate = load_ccnl(agreement).level_by_code("DIRIGENTE").base_salary
    assert rate.value_at(date(2020, 1, 1)) == Decimal("3610.60")
    assert rate.value_at(date(2020, 12, 31)) == Decimal("3610.60")
    assert rate.value_at(date(2021, 1, 1)) == Decimal("3616.60")
