"""2018, 2022 and 2024 signed renewals, Art. 44, one-off wage installments.

The 2022 renewal PDF pp. 7-8 grants EUR 150 in two equal payments,
July and October 2022, at 70% for an apprentice; 2018 PDF pp. 26-27
likewise grants EUR 150, paid April and July 2018. Both exclude TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.una_tantum.rules import una_tantum_events
from ccnl_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
)
from ccnl_engine.run.models import RunKind
from ccnl_engine.run.types import PeriodId

if TYPE_CHECKING:
    from ccnl_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _paid(
    year: int,
    month: int,
    sector: str,
    level: str,
    *,
    start: date = date(2015, 1, 1),
    apprentice: bool = False,
    ended: date | None = None,
    kind: RunKind = RunKind.REGULAR,
) -> Decimal:
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=year, month=month),
            payment_date=date(year, month, 27),
            level_code=level,
            employment_period=EmploymentPeriod(start, ended_on=ended),
            opening_state=PeriodState.zero(),
            weekly_hours=None,
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            contract_type=Apprentice(months_elapsed=6) if apprentice else Permanent(),
            category=None,
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=Decimal(0),
            employer=SimpleNamespace(subsector=sector),
        ),
    )
    events, _ = una_tantum_events(
        request, load_ccnl("legno-lapidei-artigianato-confartigianato"), kind
    )
    assert all(not e.in_tfr_base for e in events)
    return sum((e.amount for e in events), Decimal(0))


def test_2022_one_off_wood_and_stone() -> None:
    """Art. 44 pp. 7-8: EUR 150 / 2 = EUR 75 in July and October 2022."""
    for sector, level in (("legno", "D"), ("lapidei", "5")):
        assert _paid(2022, 7, sector, level) == Decimal(75)
        assert _paid(2022, 10, sector, level) == Decimal(75)
        assert _paid(2022, 6, sector, level) == Decimal(0)
        assert _paid(2022, 7, sector, level, apprentice=True) == Decimal("52.50")
        assert _paid(2022, 7, sector, level, start=date(2022, 4, 30)) == Decimal("1.88")


def test_2022_apprentice_both_installments() -> None:
    """2022 renewal p. 7: EUR 150 / 2 x 70% = EUR 52.50 each."""
    for sector, level in (("legno", "D"), ("lapidei", "5")):
        assert _paid(2022, 7, sector, level, apprentice=True) == Decimal("52.50")
        assert _paid(2022, 10, sector, level, apprentice=True) == Decimal("52.50")
        assert _paid(2022, 9, sector, level, apprentice=True) == Decimal(0)


def test_2018_one_off_wood_and_stone() -> None:
    """Art. 44 pp. 26-27: EUR 150 / 2 = EUR 75 in April and July 2018."""
    for sector, level in (("legno", "D"), ("lapidei", "5")):
        assert _paid(2018, 4, sector, level) == Decimal(75)
        assert _paid(2018, 7, sector, level) == Decimal(75)
        assert _paid(2018, 5, sector, level) == Decimal(0)
        assert _paid(2018, 4, sector, level, apprentice=True) == Decimal("52.50")
        assert _paid(2018, 4, sector, level, start=date(2018, 2, 28)) == Decimal("2.88")


def test_2024_one_off_wood_and_stone() -> None:
    """2024 renewal art. 44 p. 7: EUR 130 / 2 = EUR 65, 70% = EUR 45.50."""
    for sector, level in (("legno", "D"), ("lapidei", "5")):
        assert _paid(2024, 4, sector, level) == Decimal(65)
        assert _paid(2024, 5, sector, level) == Decimal(65)
        assert _paid(2024, 6, sector, level) == Decimal(0)
        assert _paid(2024, 4, sector, level, apprentice=True) == Decimal("45.50")
        assert _paid(2024, 4, sector, level, start=date(2024, 2, 29)) == Decimal("4.64")
    assert _paid(2024, 4, "legno", "D", start=date(2024, 3, 6)) == Decimal(0)
    assert _paid(
        2024, 4, "lapidei", "5", ended=date(2024, 4, 20), kind=RunKind.TERMINATION
    ) == Decimal(130)


def test_2018_and_2022_one_off_on_exit() -> None:
    """Both Art. 44 clauses pay the future EUR 75 to a worker who leaves."""
    assert _paid(
        2018, 5, "legno", "D", ended=date(2018, 5, 23), kind=RunKind.TERMINATION
    ) == Decimal(75)
    assert _paid(
        2022, 8, "lapidei", "5", ended=date(2022, 8, 23), kind=RunKind.TERMINATION
    ) == Decimal(75)
    assert _paid(2018, 4, "legno", "D", start=date(2018, 3, 14)) == Decimal(0)
    assert _paid(2022, 7, "lapidei", "5", start=date(2022, 5, 4)) == Decimal(0)
