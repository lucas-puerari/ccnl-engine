"""Recapito Art. 46, signed CCNL 8 February 2011, PDF pp. 45-46."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("recapito-corrispondenza-fise")


@pytest.mark.parametrize(
    ("category", "level", "june_inps", "june_top_up", "july_top_up"),
    [
        pytest.param(
            WorkerCategory.OPERAIO, "5", "933.91", "495.11", "28.02", id="operative"
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, "4", "1032.79", "578.53", "30.99", id="clerk"
        ),
    ],
)
def test_june_and_july_pay(
    category: WorkerCategory,
    level: str,
    june_inps: str,
    june_top_up: str,
    july_top_up: str,
) -> None:
    """Art. 46 p. 45: the operative goes to half on June 30, the clerk July 1.

    June: operative EUR 1457.04/26 x 25.5, clerk EUR 1611.32/26 x 26.
    INPS insures 25 days at .6666 of the respective quota, none on day 181.
    July 1 is half of one quota in both tiers, without INPS.
    """
    for month, day, indemnity, top_up in (
        (6, 30, june_inps, june_top_up),
        (7, 1, "0.00", july_top_up),
    ):
        result = commercio_run(
            SicknessEpisode("s", date(2026, 1, 1), date(2026, month, day)),
            ccnl_id="recapito-corrispondenza-fise",
            level_code=level,
            month=month,
            category=category,
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
        )
        (decision,) = [d for d in result.decisions if d.capability == "sickness"]
        assert decision.inputs["inps_indemnity"] == Decimal(indemnity)
        assert decision.inputs["employer_integration"] == Decimal(top_up)


def test_last_month_of_ordinary_protection() -> None:
    """Art. 46 p. 46: December is within 12 months; EUR 1457.04 x .50."""
    result = commercio_run(
        SicknessEpisode("s", date(2026, 1, 1), date(2026, 12, 31)),
        ccnl_id="recapito-corrispondenza-fise",
        level_code="5",
        month=12,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["window_days"] == Decimal(365)
    assert decision.inputs["employer_integration"] == Decimal("728.52")
