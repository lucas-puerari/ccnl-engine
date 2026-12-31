"""Pay the main home-work shares on EUR 1,000 in full-tariff earnings.

The contribution-exempt expenses in Calzature and Pelli are not posted.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_GRAFICA = "grafica-editoria-aieg"
_CALZATURE = "calzaturiero-assocalzaturifici"
_ORAFI = "orafi-argentieri-industria-federorafi"
_PELLI = "pelli-cuoio-industria-assopellettieri"
_TESSILE = "tessile-pmi-uniontessile"
_LEGNO = "legno-arredamento-federlegno"


@pytest.mark.parametrize(
    ("agreement", "level", "role", "indirect", "expenses", "incapacity", "reserve"),
    [
        pytest.param(
            _GRAFICA,
            "D1",
            "lavorante_a_domicilio",
            180,
            0,
            0,
            60,
            marks=pytest.mark.census(_GRAFICA),
            id=_GRAFICA,
        ),
        pytest.param(
            _CALZATURE,
            "2",
            "lavorante_a_domicilio",
            225,
            0,
            0,
            74,
            marks=pytest.mark.census(_CALZATURE),
            id=_CALZATURE,
        ),
        pytest.param(
            _ORAFI,
            "3",
            "lavorante_a_domicilio",
            220,
            0,
            0,
            74,
            marks=pytest.mark.census(_ORAFI),
            id=_ORAFI,
        ),
        pytest.param(
            _PELLI,
            "2",
            "home_worker",
            225,
            0,
            0,
            74,
            marks=pytest.mark.census(_PELLI),
            id=_PELLI,
        ),
        pytest.param(
            _TESSILE,
            "3",
            "home_worker",
            220,
            20,
            5,
            74,
            marks=pytest.mark.census(_TESSILE),
            id=_TESSILE,
        ),
        pytest.param(
            _LEGNO,
            "AE2",
            "lavorante_a_domicilio",
            220,
            0,
            0,
            74,
            marks=pytest.mark.census(_LEGNO),
            id=_LEGNO,
        ),
    ],
)
def test_tariff_shares(
    agreement: str,
    level: str,
    role: str,
    indirect: int,
    expenses: int,
    incapacity: int,
    reserve: int,
) -> None:
    """The posted shares are 18/22/22.5%, 0/2%, 0/0.5%, and 6/7.4%."""
    result = commercio_run(
        ccnl_id=agreement,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({role}),
        facts=PeriodFacts(
            home_work=HomeWorkFacts(Decimal(1000), measured_hours=Decimal(1))
        ),
    )
    amounts = {
        prefix: sum(
            (i.amount for i in result.pay_items if i.item_id.startswith(prefix)),
            Decimal(0),
        )
        for prefix in (
            "base_salary",
            "allowance_home_work_indirect",
            "allowance_home_work_expenses",
            "allowance_home_work_incapacity",
            "tfr_",
        )
    }
    assert amounts["base_salary"] == Decimal(1000)
    assert amounts["allowance_home_work_indirect"] == Decimal(indirect)
    assert amounts["allowance_home_work_expenses"] == Decimal(expenses)
    assert amounts["allowance_home_work_incapacity"] == Decimal(incapacity)
    deduction = (
        Decimal(1000 + indirect + expenses + incapacity) * Decimal("0.005")
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert amounts["tfr_"] == Decimal(reserve) - deduction


@pytest.mark.census("grafica-editoria-aieg")
def test_grafica_tariff_floor() -> None:
    """Art. 47(e): EUR 1,663.88 / 173 x 8 x 107% = EUR 82.33."""
    result = commercio_run(
        ccnl_id=_GRAFICA,
        level_code="D1",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(
            home_work=HomeWorkFacts(Decimal(70), measured_hours=Decimal(8))
        ),
    )
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    ] == [Decimal("82.33")]
