"""The selected contractual entry-pay clause reaches the monthly pay decision."""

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
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_craft_driver_is_paid_under_the_named_entry_clause() -> None:
    """The named craft entry clause decides the June pay.

    Art. 5 craft section: C3 June 2026 minimum 1971.61 x 85% =
    1675.87; add EPA 50.00 and EDR 10.04 for a monthly 1735.91.
    Art. 11 ter instead applies 90%, giving 1774.45 + 60.04 = 1834.49.
    """
    result = commercio_run(
        month=6,
        ccnl_id="logistica-trasporto-confetra-viaggiante",
        level_code="C3",
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(entry_pay=True, entry_pay_clause="craft_art_5"),
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        employer=EmployerProfile(headcount=Headcount(12), subsector="artigianato"),
    )
    assert result.period_gross == Decimal("1735.91")
    assert not any(i.code == "entry_pay_clause_unstated" for i in result.issues)


@pytest.mark.census("logistica-trasporto-confetra")
def test_cashier_apprentice_takes_five_percent_of_own_pay() -> None:
    """The art. 57 c. 8 minimum is 1970.37 x 75% = 1477.78.

    Art. 15 c. 1 pays a cashier 5% of the minimum plus the full EPA:
    (1477.78 + 30.00) x 5% = 75.39. With EDR 10.00, gross is 1593.17.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                level_code="3S",
                contract_type=Apprentice(months_elapsed=5, track="standard"),
                employment_period=EmploymentPeriod(date(2026, 1, 1), None),
                pension_fund=NoPensionFund(),
                roles=frozenset({"cassiere"}),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal("1593.17")
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("allowance_INDENNITA_CASSA")
    ] == [Decimal("75.39")]
