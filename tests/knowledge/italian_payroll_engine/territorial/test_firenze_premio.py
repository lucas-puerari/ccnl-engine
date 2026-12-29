"""Florence ANCE impiegati (February 2026 table, p. 1).

Premio di produzione by level, trasporto 60 and mensa 120 a month; the EVR
is frozen ("al momento fermo") and stays a missing value.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.agreement.validity.rules import SeriesGapError
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from italian_payroll_engine.territorial.loaders import load_territorial_tables
from italian_payroll_engine.territorial.models import TerritorialElement
from italian_payroll_engine.types import present


def test_firenze_february_fixed_pay() -> None:
    """The provincial premium completes the national fixed monthly salary."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=2),
            payment_date=date(2026, 2, 27),
            employment=Employment(
                ccnl_id="edilizia-ance-impiegati",
                level_code="1",
                contract_type=Permanent(),
                category=WorkerCategory("impiegato"),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(work_province="IT-FI"),
        )
    )
    items = {item.item_id: item.amount for item in result.pay_items}
    assert items["allowance_premio_produzione_2026-02-regular"] == Decimal("186.62")
    assert items["base_salary_2026-02-regular"] == Decimal("1067.36")
    assert items["allowance_CONTINGENZA_2026-02-regular"] == Decimal("512.87")
    assert items["allowance_EDR_2026-02-regular"] == Decimal("10.33")
    fixed = (
        "base_salary_2026-02-regular",
        "allowance_CONTINGENZA_2026-02-regular",
        "allowance_EDR_2026-02-regular",
        "allowance_premio_produzione_2026-02-regular",
    )
    assert sum((items[key] for key in fixed), Decimal(0)) == Decimal("1777.18")
    codes = {issue.code for issue in result.issues}
    assert "territorial_table_missing" not in codes
    assert "territorial_value_missing" in codes
    assert items["allowance_mensa_2026-02-regular"] == Decimal("120.00")
    assert items["allowance_trasporto_2026-02-regular"] == Decimal("60.00")
    assert "no value of evr for" in next(
        issue.message
        for issue in result.issues
        if issue.code == "territorial_value_missing"
    )


def _operai(code: str) -> TerritorialElement:
    (table,) = (
        t
        for t in load_territorial_tables("edilizia-industria")
        if "IT-FI" in t.provinces
    )
    (element,) = (
        e
        for e in table.elements
        if e.code == code and e.categories == frozenset({WorkerCategory("operaio")})
    )
    return element


def test_firenze_september_operai_hourly_elements() -> None:
    """September 2026 table, p. 2: ITS 1.13-1.57, trasporto 0.41, mensa 1.00."""
    day = date(2026, 9, 1)
    its = _operai("its")
    assert [present(its.amount_for(level)).value_at(day) for level in "1234"] == [
        Decimal("1.13"),
        Decimal("1.31"),
        Decimal("1.46"),
        Decimal("1.57"),
    ]
    assert present(_operai("trasporto").value).value_at(day) == Decimal("0.41")
    assert present(_operai("mensa").value).value_at(day) == Decimal("1.00")
    with pytest.raises(SeriesGapError):
        present(its.amount_for("1")).value_at(date(2026, 8, 31))
