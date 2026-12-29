"""2014 signed CCNL art. 56, PDF pp. 60-61, wood home workers only.

On EUR 1,000 of full tariffs the replacement is 22% = EUR 220 and the
expense allowance is 2% = EUR 20. The TFR provision is EUR 74, less
0.5% of the EUR 1,240 contribution base (EUR 6.20), hence EUR 67.80.
Stone has no such tariff clause.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_home_worker_receives_indirect_pay_and_expenses() -> None:
    """The caller supplies the finished work's full tariff."""
    result = commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000)), presence_days=15),
    )
    assert [i.amount for i in result.pay_items if "home_work" in i.item_id] == [
        Decimal("220.00"),
        Decimal("20.00"),
    ]
    assert [i.amount for i in result.pay_items if i.item_id.startswith("tfr_")] == [
        Decimal("67.80")
    ]


def test_stone_cannot_receive_wood_home_worker_clause() -> None:
    """Even the wood role must not create wood allowances for a stone worker."""
    with pytest.raises(InvalidInputError, match="does not pay as a home worker"):
        commercio_run(
            month=1,
            employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei"),
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code="5",
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            roles=frozenset({"lavorante_a_domicilio"}),
            facts=PeriodFacts(home_work=HomeWorkFacts(Decimal(1000)), presence_days=15),
        )
