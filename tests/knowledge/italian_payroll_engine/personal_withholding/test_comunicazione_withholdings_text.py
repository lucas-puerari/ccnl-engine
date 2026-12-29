"""Area comunicazione: the disciplinary fine and the union dues.

- Art. 46 of the renewal of 18 November 2024 (PDF p. 15): "multa sino a tre ore di
  lavoro normale".
- Art. 9 of 2018 (PDF p. 10): "la trattenuta mensile in percentuale nella misura
  dell'1% sui salari base contrattuali e sull'indennità di contingenza".

Level 4 in March 2026: 1,808.56, an hour 1,808.56 / 173 = 10.4541.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan, issues
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("fine", "withheld", "above"),
    [("10.45", "10.45", False), ("31.36", "31.36", False), ("60", "31.36", True)],
    ids=["one-hour", "three-hours", "above"],
)
def test_the_fine_stops_at_three_hours(
    fine: str, withheld: str, *, above: bool
) -> None:
    """The gross pay does not move."""
    result = artisan(DisciplinaryFineEvent(date(2026, 3, 10), Decimal(fine)))

    assert result.period_gross == Decimal("1808.56")
    assert amounts(result, "disciplinary_fine") == [Decimal(withheld)]
    assert ("disciplinary_fine_above_cap" in issues(result)) is above


@pytest.mark.parametrize(
    ("since", "dues"),
    [(None, []), (date(2026, 4, 1), []), (date(2026, 1, 1), ["18.09"])],
    ids=["no-delegation", "from-april", "from-january"],
)
def test_the_union_dues(since: date | None, dues: list[str]) -> None:
    """1% of the pay of the level, not of the increments of six years."""
    result = artisan(hired=date(2020, 1, 1), union_dues_from=since)

    assert result.period_gross == Decimal("1846.51")
    assert amounts(result, "union_dues") == [Decimal(a) for a in dues]
