"""Edilizia ANCE: the operai discontinui of the art. 6 tables b) and c).

Milan, April 2026, 192 hours worked and one paid holiday.  The rows D1
(5.81 an hour) and D2 (5.17) are monthly 1,208.48 and 1,075.36 over the
divisor 208 of art. 11; the holiday pays 9.6 hours (art. 17), so 201.6
hours: D1 5.81 x 201.6 = 1,171.30, the ex contingenza 512.87 / 208 = 2.47
x 201.6 = 497.95, the EDR 0.05 x 201.6 = 10.08; D2 5.17 x 201.6 = 1,042.27,
its EDR 0.04 x 201.6 = 8.06.  Prevedi takes 0.0570 an hour of the
row b): 192 x 0.0570 = 10.94, 11 to the euro.  The Milan table of March
2026 prices the ITS of the "guardiano, fattorino" at 1.04 and the EVR at
0.22 an hour, on the 192 hours worked: 199.68 and 42.24.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    PaidHolidayDays,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

pytestmark = pytest.mark.legal_scenario


def _run(
    level: str, hours: int, *, sick: bool = False
) -> tuple[dict[str, Decimal], frozenset[str]]:
    episode = SicknessEpisode(
        episode_id="e1",
        started_on=date(2026, 4, 13),
        ended_on=date(2026, 4, 15),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 4),
            payment_date=date(2026, 4, 30),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False, headcount=Headcount(10)
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(hours)),
                work_province="IT-MI",
                events=(episode,) if sick else (),
                paid_holiday_days=None if sick else PaidHolidayDays(1),
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
            current_year=employment_only(),
        )
    )
    items = {
        i.item_id.replace("2026-04-regular", ""): i.amount for i in result.pay_items
    }
    return items, frozenset(i.code for i in result.issues)


@pytest.mark.census("edilizia-ance")
def test_the_row_b_pays_208ths_and_96_holiday_hours() -> None:
    """D1: the hourly minimum of the row b), 9.6 hours for the holiday."""
    items, issues = _run("D1", 192)

    assert items["base_salary_"] == Decimal("1171.30")
    assert items["allowance_CONTINGENZA_"] == Decimal("497.95")
    assert items["allowance_EDR_"] == Decimal("10.08")
    assert items["pension_fund_employer_"] == Decimal(11)
    assert items["allowance_its_"] == Decimal("199.68")
    # Art. 38: "per un massimo di 173": 0.22 x 173
    assert items["allowance_evr_"] == Decimal("38.06")
    assert "territorial_value_missing" not in issues


@pytest.mark.census("edilizia-ance")
def test_the_row_c_pays_its_own_minimum_and_edr() -> None:
    """D2: the row c) of the custodi with lodging, the EDR at 80%."""
    items, _ = _run("D2", 192)

    assert items["base_salary_"] == Decimal("1042.27")
    assert items["allowance_CONTINGENZA_"] == Decimal("497.95")
    assert items["allowance_EDR_"] == Decimal("8.06")


def test_a_short_illness_pays_the_riposi_on_208ths() -> None:
    """Monday 13 to Wednesday 15 April: 28.8 hours at 5.81 + 2.465721 + 1.04.

    A day is a fifth of the 48 hours of art. 6, 9.6 as for a holiday: 9.315721 x
    28.8 = 268.29: 4.95% = 13.28 in cash, 18.5% = 49.63.
    """
    items, _ = _run("D1", 168, sick=True)

    assert items["_evt0_riposi_annui_sickness0"] == Decimal("13.28")
    assert items["_evt0_cassa_edile_sickness0"] == Decimal("49.63")
