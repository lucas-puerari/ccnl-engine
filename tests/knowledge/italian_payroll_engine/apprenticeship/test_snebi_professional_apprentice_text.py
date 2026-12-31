"""SNEBI Art. 40 uses profile steps rather than individual pay parameters."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.turismo_cases import amount


@pytest.mark.census("consorzi-di-bonifica-snebi")
@pytest.mark.parametrize(("months", "gross"), [(11, "1641.56"), (12, "1779.63")])
def test_specialized_worker_profile(months: int, gross: str) -> None:
    """The one-year path trains at D107 and qualifies at D116."""
    year, month = divmod(2026 * 12 + 2 - months, 12)
    result = commercio_run(
        ccnl_id="consorzi-di-bonifica-snebi",
        level_code="D116",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(year, month + 1, 1)),
        contract_type=Apprentice(
            months, suspension_days=(), hired_on_unemployment_benefit=False
        ),
    )
    assert result.period_gross == Decimal(gross)


@pytest.mark.census("consorzi-di-bonifica-snebi")
@pytest.mark.parametrize(
    ("level", "category", "term", "first", "later", "qualified"),
    [
        pytest.param(
            "A134",
            WorkerCategory.IMPIEGATO,
            36,
            "1948.39",
            "1963.73",
            "2055.79",
            id="a134",
        ),
        pytest.param(
            "A135",
            WorkerCategory.IMPIEGATO,
            36,
            "1963.73",
            "2055.79",
            "2071.13",
            id="a135",
        ),
        pytest.param(
            "B128_clerk",
            WorkerCategory.IMPIEGATO,
            36,
            "1779.63",
            "1948.39",
            "1963.73",
            id="b128",
        ),
        pytest.param(
            "B132_clerk",
            WorkerCategory.IMPIEGATO,
            36,
            "1779.63",
            "1948.39",
            "2025.10",
            id="b132",
        ),
        pytest.param(
            "C118",
            WorkerCategory.OPERAIO,
            24,
            "1764.28",
            "1779.63",
            "1810.32",
            id="c118",
        ),
        pytest.param(
            "C127",
            WorkerCategory.OPERAIO,
            24,
            "1764.28",
            "1779.63",
            "1948.39",
            id="c127",
        ),
    ],
)
def test_art_40_profiles(
    level: str,
    category: WorkerCategory,
    term: int,
    first: str,
    later: str,
    qualified: str,
) -> None:
    """Use two lower profiles in year one and one throughout remaining training."""
    for months, gross in (
        (11, first),
        (12, later),
        (term - 1, later),
        (term, qualified),
    ):
        year, month = divmod(2026 * 12 + 2 - months, 12)
        result = commercio_run(
            ccnl_id="consorzi-di-bonifica-snebi",
            level_code=level,
            category=category,
            employment_period=EmploymentPeriod(date(year, month + 1, 1)),
            contract_type=Apprentice(
                months, suspension_days=(), hired_on_unemployment_benefit=False
            ),
        )
        assert amount(result, "base_salary_2026-03-regular") == Decimal(gross)


@pytest.mark.census("consorzi-di-bonifica-snebi")
def test_apprentice_sickness_seventy_days() -> None:
    """The last full EUR 63.14 quota contains EUR 21.05 of employer pay."""
    last = date(2026, 3, 2)
    netted_gross = []
    for days in (70, 71):
        event = SicknessEpisode("leave", last - timedelta(days=days - 1), last)
        result = commercio_run(
            event,
            ccnl_id="consorzi-di-bonifica-snebi",
            level_code="D116",
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(
                date(2025, 9, 1), probation_until=date(2025, 10, 1)
            ),
            contract_type=Apprentice(
                6, suspension_days=(), hired_on_unemployment_benefit=False
            ),
        )
        assert amount(result, "_inps") == Decimal("42.09")
        netted_gross.append(result.period_gross - result.unpaid_absence_deduction)
    assert netted_gross == [Decimal("1641.56"), Decimal("1620.51")]
