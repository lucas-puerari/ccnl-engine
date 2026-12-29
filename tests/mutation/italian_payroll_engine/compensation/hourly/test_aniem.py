"""Edilizia PMI Confapi Aniem: the operai paid by the hour with the Edilcassa.

Level 3 operaio hired in 2020: minimo 1,414.38, ex contingenza 520.00, EDR
10.33.  Art. 11: the hourly quota is 1/173 of the monthly elements; Art. 5
the 4.95% riposi annui in cash, Art. 18 the 18.5% accrued with the
Edilcassa, 14.20% of it withheld (Allegato E), both on the minimo and the
contingenza; Art. 26 the sick pay of the operai by hourly coefficients.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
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
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.legal_scenario

_ANIEM = "edilizia-pmi-confapi-aniem"


def _run(
    month: int, hours: Decimal, events: tuple[WorkEvent, ...] = ()
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_ANIEM,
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
    return regular_period(
        employment=employment,
        month=month,
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(hours),
        events=events,
    )


def _items(result: PeriodResult, prefix: str = "") -> dict[str, Decimal]:
    return {
        i.item_id.removeprefix(prefix).rsplit("_2026", 1)[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith(prefix)
    }


def test_a_month_of_160_hours() -> None:
    """160 hours of March 2026.

    Minimo 1,414.38 x 160 / 173 = 1,308.10, contingenza 480.92, EDR 9.55.
    Percentage base (1,414.38 + 520.00) x 160 / 173 = 1,789.02: 4.95% =
    88.56 in cash, 18.5% = 330.97 earned and 14.2% = 254.04 withheld.
    """
    items = _items(_run(3, Decimal(160)))

    assert items["base_salary"] == Decimal("1308.10")
    assert items["allowance_CONTINGENZA"] == Decimal("480.92")
    assert items["allowance_EDR"] == Decimal("9.55")
    assert items["riposi_annui"] == Decimal("88.56")
    assert items["cassa_edile"] == Decimal("330.97")
    assert items["cassa_edile_accrual"] == Decimal("254.04")


def test_a_sick_month_pays_the_coefficients_of_art_26() -> None:
    """Sick from 1 to 31 January 2026, no hour worked.

    The hourly base 1,934.38 / 173 = 11.181387 on 40 / 6 hours: 74.5426 a
    day, six days a week without Sundays and holidays.  Days 1-3 of an
    illness of more than 12 days at 1.0495: Friday 2 and Saturday 3, 156.46.
    Days 4-20 the INPS pays at 0.3795: 13 days; days 21-31 at 0.1565: 10
    days; 74.5426 x (4.9335 + 1.565) = 484.42.  The Edilcassa earns the
    18.5% of the 160 normal hours, 330.97.
    """
    episode = SicknessEpisode(
        episode_id="e1",
        started_on=date(2026, 1, 1),
        ended_on=date(2026, 1, 31),
        inps_base=InpsSicknessBase(Decimal(2000), Decimal(0), paid_days=26),
    )
    items = _items(_run(1, Decimal(0), (episode,)), "2026-01-regular_evt0_")

    assert items["crnz"] == Decimal("156.46")
    assert items["intg"] == Decimal("484.42")
    assert items["cassa_edile_sickness0"] == Decimal("330.97")


def test_the_operai_take_twelve_monthly_payments_and_the_comporto() -> None:
    """The gratifica is accrued with the Edilcassa; 270 or 365 days of job."""
    ccnl = load_ccnl(_ANIEM)
    months = ccnl.parameters.additional_months_by_category[WorkerCategory.OPERAIO]
    rules = ccnl.work_rules
    assert rules is not None
    operai = rules.sickness_rules_by_category[WorkerCategory.OPERAIO]

    assert months.value_at(date(2026, 1, 1)) == 12
    assert [
        (b.seniority_months_from, b.comporto_days) for b in operai.comporto_bands
    ] == [
        (0, 270),
        (42, 365),
    ]
