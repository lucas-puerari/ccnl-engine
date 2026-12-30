"""Edilizia ANCE operai: the sick pay of Art. 26 and the Cassa Edile.

Alessandria, level 3 operaio, sick from 1 to 31 January 2026, no hour
worked.  The hourly base of Art. 26 is the minimo and the ex contingenza,
(1,387.56 + 519.16) / 173 = 11.021503, with the ITS of 1.50 an hour of the
provincial table: 12.521503, on 40 / 6 hours a day, 83.47669.  Days 1-3 of
an illness of more than 12 days at 1.0495 (Friday 2 and Saturday 3):
175.22.  INPS days 4-20, thirteen days at 0.3795, and days 21-31, ten at
0.1565: 83.47669 x 6.4985 = 542.47.  The Cassa Edile takes the 18.5% of the
160 normal hours on the base of the table with the mensa of 0.40,
12.921503: 2,067.44 x 18.5% = 382.48.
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


def _sick(first: date, last: date) -> dict[str, Decimal]:
    episode = SicknessEpisode(
        episode_id="e1",
        started_on=first,
        ended_on=last,
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="3",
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
                ordinary_hours_worked=ContributableHours(Decimal(0)),
                work_province="IT-AL",
                events=(episode,),
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
            current_year=employment_only(),
        )
    )
    prefix = "2026-01-regular_evt0_"
    return {
        i.item_id.removeprefix(prefix): i.amount
        for i in result.pay_items
        if i.item_id.startswith(prefix)
    }


def test_a_sick_month_pays_art_26_with_the_its() -> None:
    """The ITS paid by the hour joins the hourly base of the sick pay.

    The 18.5% is on 160 hours at 12.981214, the mensa and the EDR in: 384.24.
    """
    items = _sick(date(2026, 1, 1), date(2026, 1, 31))

    assert items["crnz"] == Decimal("175.22")
    assert items["intg"] == Decimal("542.47")
    assert items["cassa_edile_sickness0"] == Decimal("384.24")
    assert "riposi_annui_sickness0" not in items


def test_a_short_illness_pays_the_riposi_of_its_carenza() -> None:
    """Monday 12 to Wednesday 14 January: 24 hours at 12.981214, 311.55.

    4.95% = 15.42 in cash, 18.5% = 57.64 earned; no coefficient on the
    waiting days of an illness of at most 6 days.
    """
    items = _sick(date(2026, 1, 12), date(2026, 1, 14))

    assert items["riposi_annui_sickness0"] == Decimal("15.42")
    assert items["cassa_edile_sickness0"] == Decimal("57.64")
    assert items.get("crnz", Decimal(0)) == Decimal(0)
