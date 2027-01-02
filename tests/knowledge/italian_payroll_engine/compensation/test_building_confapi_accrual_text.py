"""Edilizia PMI Confapi Aniem, Allegato E par. 4: a month with no hour worked.

PDF p. 194: the conventional net does not apply, "le imposte ed i contributi
effettivi sugli accantonamenti sono detratti dall'impresa dagli accantonamenti
stessi".  Level 3 operaio, January 2026, sick for the 160 hours of the month:
1,934.38 / 173 x 160 = 1,789.02, 18.5% = 330.97.  The run withholds 89.33 of
contributions on 972 and 166.55 of IRPEF on 1,895.29, so the accrual bears
330.97 x 89.33 / 972 = 30.42 and (330.97 - 30.42) x 166.55 / 1,895.29 =
26.41: 274.14 is set aside, not the conventional 14.2%, 254.04.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("edilizia-pmi-confapi-aniem")
def test_the_accrual_of_a_sick_month_bears_its_real_withholdings() -> None:
    """The gross accrual less its share of the contributions and of the IRPEF."""
    worker = Employment(
        ccnl_id="edilizia-pmi-confapi-aniem",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
        tfr_treasury_fund=False,
    )
    sickness = SicknessEpisode(
        episode_id="e1",
        started_on=date(2026, 1, 1),
        ended_on=date(2026, 1, 31),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )
    result = regular_period(
        employment=worker,
        month=1,
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal(0)),
        events=(sickness,),
        employer=EmployerProfile(
            provincial_pay_element=False, headcount=Headcount(10), cigs_indotto=False
        ),
    )
    amounts = {
        i.item_id.removeprefix("2026-01-regular_evt0_"): i.amount
        for i in result.pay_items
    }

    assert amounts["cassa_edile_sickness0"] == Decimal("330.97")
    assert amounts["cassa_edile_sickness0_accrual"] == Decimal("274.14")
