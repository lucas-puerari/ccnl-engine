"""Florence ANCE monthly production premium (February 2026 table, p. 1)."""

from datetime import date
from decimal import Decimal

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.inputs import Permanent, WorkerCategory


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
    assert "evr, mensa, trasporto" in next(
        issue.message
        for issue in result.issues
        if issue.code == "territorial_value_missing"
    )
