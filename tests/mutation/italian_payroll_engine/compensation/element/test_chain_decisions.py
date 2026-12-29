"""Monthly contractual pay, including the apprentice's own role supplement."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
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
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period


def test_cashier_apprentice_is_paid_on_their_own_minimum_and_epa() -> None:
    """Check the apprentice cashier's own monthly pay.

    Logistica art. 57 c. 8 and art. 15 c. 1: 1970.37 x 75% =
    1477.78; EPA 30 and EDR 10 stay whole. Cashier supplement is
    (1477.78 + 30) x 5% = 75.39, hence gross 1593.17 in June 2026.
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
    assert {
        item.item_id: item.amount
        for item in result.pay_items
        if item.item_id.startswith(("base_salary", "allowance_"))
    } == {
        "base_salary_2026-06-regular": Decimal("1477.78"),
        "allowance_EPA_2026-06-regular": Decimal("30.00"),
        "allowance_EDR_2021_2026-06-regular": Decimal("10.00"),
        "allowance_INDENNITA_CASSA_2026-06-regular": Decimal("75.39"),
    }


def test_named_craft_clause_pays_less_than_the_default_entry_clause() -> None:
    """Apply the selected craft entry clause.

    Logistica craft art. 5: June 2026 C3 minimum 1971.61 x 85% =
    1675.87; EPA 50 + EDR 10.04 produce 1735.91, not the art. 11 ter
    90% minimum 1774.45 and gross 1834.49.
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
    assert not any(issue.code == "entry_pay_clause_unstated" for issue in result.issues)


def test_flat_domestic_pay_rejects_hours_above_the_monthly_ceiling() -> None:
    """Reject hours beyond the flat monthly pay regime.

    Domestic CCNL art. 14(2): monthly minimum stops at 30 weekly hours;
    31 hours is outside the flat-pay regime, even against a 40-hour week.
    """
    employment = Employment(
        ccnl_id="lavoro-domestico-convivente-orario-ridotto",
        level_code="B",
        contract_type=Permanent(),
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        weekly_hours=WeeklyHours(Decimal(31)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    with pytest.raises(InvalidInputError, match="up to 30") as error:
        regular_period(employment=employment)
    assert error.value.field == "Employment.weekly_hours"
    assert error.value.feature == "employment_facts"
