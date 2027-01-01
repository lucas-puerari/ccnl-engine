"""The net cap after the training, and in the month the training ends inside.

Pulizia artigianato art. 58 point 7, level 5 in March 2026: the ceiling of
1,393.14 at 9.19% is 1,343.58 at the 5.84% of an apprentice, 49.56 less.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.employment.metal_builders import crafts_run

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_HIRED = EmploymentPeriod(date(2025, 1, 1))


def _gross(
    end: date,
    *,
    ccnl: str = "pulizia-artigianato-confartigianato",
    track: str = "1-gruppo-4anni-L5",
    level: str = "5",
    elapsed: int = 48,
) -> Decimal:
    result = commercio_run(
        ccnl_id=ccnl,
        level_code=level,
        contract_type=Apprentice(
            months_elapsed=elapsed,
            track=track,
            training_ends_on=end,
            hired_on_unemployment_benefit=False,
        ),
        employment_period=_HIRED,
    )
    return result.period_gross


@pytest.mark.parametrize(
    ("end", "gross"),
    [
        pytest.param(date(2026, 3, 31), "1343.58", id="in-training"),
        pytest.param(date(2026, 3, 15), "1343.58", id="ends-inside"),
        pytest.param(date(2026, 2, 28), "1343.58", id="after"),
        pytest.param(date(2025, 3, 1), "1343.58", id="last-month-of-the-year"),
        pytest.param(date(2025, 2, 28), "1393.14", id="after-the-year"),
    ],
)
def test_the_cap_lasts_as_long_as_the_lower_contributions(
    end: date, gross: str
) -> None:
    """The whole pay is cut in training and for a year after it."""
    assert _gross(end) == Decimal(gross)


def test_a_clause_on_the_training_alone_ends_with_it() -> None:
    """Turismo art. 58 c. 3 says nothing of the worker kept on."""
    after, later = (
        _gross(end, ccnl="turismo-federalberghi", track="standard", level="4")
        for end in (date(2026, 2, 28), date(2024, 2, 28))
    )

    assert after == later


def test_only_the_converted_stretch_is_capped_for_lapidei() -> None:
    """2013 renewal p. 35: cap EUR 2,111.34 to EUR 2,035.98 after training.

    In a split March, 10/22 stays at level C; 12/22 is capped: EUR 2,070.23.
    """
    inside, after = (
        _gross(
            end,
            ccnl="lapidei-industria",
            track="professionalizzante_c_as",
            level="C",
            elapsed=32,
        )
        for end in (date(2026, 3, 15), date(2026, 2, 28))
    )

    assert (inside, after) == (Decimal("2070.23"), Decimal("2035.98"))


@pytest.mark.parametrize(
    ("end", "gross"),
    [
        pytest.param(date(2026, 3, 31), "1598.03", id="in-training"),
        pytest.param(date(2026, 3, 15), "1630.19", id="ends-inside"),
        pytest.param(date(2026, 2, 28), "1656.98", id="after"),
    ],
)
def test_the_days_after_the_training_are_paid_whole(end: date, gross: str) -> None:
    """Metal crafts art. 27 point 9 caps the apprentice, not the worker kept on.

    Level 4 at 100%: 1,656.98 x 0.9081 / 0.9416 is 1,598.03.  A training ended
    on the 15th has 10/22 of it, 726.38, and 12/22 of the whole, 903.81.
    """
    result = crafts_run(
        sector="metalmeccanica",
        level="4",
        category=WorkerCategory.OPERAIO,
        contract_type=Apprentice(
            months_elapsed=58,
            track="operai",
            training_ends_on=end,
            hired_on_unemployment_benefit=False,
        ),
        employment_period=EmploymentPeriod(date(2021, 5, 1)),
    )

    assert result.period_gross == Decimal(gross)
