"""A month the apprenticeship training ends inside is paid by stretches.

Assofarm level 4, hired on 1 January 2023: 1,522.17 a month as an
apprentice in its last phase, 1,652.61 at the level attained.  January 2026
has 27 payable days at the daily quota (31 less four Sundays).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PayrollEngine
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.inputs import Apprentice, EmploymentPeriod, Permanent
from ccnl_engine.period.context.request.month import services
from tests.knowledge.ccnl_engine.builders_configuration import commercio_l4, period

_ENGINE = PayrollEngine.bundled()
_WORKER = replace(
    commercio_l4(),
    ccnl_id="farmacie-municipalizzate-assofarm",
    level_code="4",
    employment_period=EmploymentPeriod(date(2023, 1, 1)),
)


def _gross(contract: Apprentice | Permanent, month: int = 1) -> Decimal:
    result = _ENGINE.calculate_period(
        period(replace(_WORKER, contract_type=contract), month)
    )
    return result.period_gross


def _ending(day: date) -> Apprentice:
    return Apprentice(36, training_ends_on=day, hired_on_unemployment_benefit=False)


@pytest.mark.parametrize(
    ("end", "gross"),
    [
        # 12 of 27 days as an apprentice, 15 qualified:
        # 1,522.17 x 12/27 + 1,652.61 x 15/27 = 676.52 + 918.12.
        (date(2026, 1, 14), Decimal("1594.64")),
        # The whole month as an apprentice, the last day included.
        (date(2026, 1, 31), Decimal("1522.17")),
        # The whole month qualified, the training over the month before.
        (date(2025, 12, 31), Decimal("1652.61")),
    ],
)
def test_the_month_of_the_end_pays_each_stretch(end: date, gross: Decimal) -> None:
    """The days up to the end as an apprentice, the days after at the level."""
    assert _gross(_ending(end)) == gross


def test_a_month_after_the_end_is_not_split() -> None:
    """February after a January end: the qualified pay."""
    assert _gross(_ending(date(2026, 1, 14)), month=2) == _gross(Permanent(), month=2)


def test_an_end_on_the_first_day_leaves_the_first_day_as_apprentice() -> None:
    """Training over on 1 January: that day as an apprentice, the rest qualified."""
    gross = _gross(_ending(date(2026, 1, 1)))
    assert Decimal("1522.17") < gross < Decimal("1652.61")


def test_a_month_that_cannot_be_split_stays_apprentice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No daily quota to split the month by: the whole month as an apprentice."""

    def _no_quota(*_: object) -> tuple[Decimal, ...]:
        msg = "no daily quota"
        raise InvalidInputError(msg)

    monkeypatch.setattr(services, "segment_shares", _no_quota)
    assert _gross(_ending(date(2026, 1, 14))) == Decimal("1522.17")
