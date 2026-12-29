"""Industria turistica: the level, the increments and the seasons of apprentices.

CCNL of 14 November 2016 (PDF pages); levels of September 2026.

- Art. 40, p. 72: "l'apprendista potrà essere inquadrato fino a due (2) livelli
  inferiori"; "la retribuzione sarà corrispondente a quella minima
  contrattualmente prevista per tale livello di inquadramento".  To C2: two
  levels below D1 1,539.69, one C3 1,601.00, none 1,706.59.
- Art. 40 bis, p. 74: up to 36 months to B2, C1, C2 and C3, 30 to D1; allegato
  4 ter, p. 306: 48 months to B2 and C1 and 42 to C2 for the artisan-like jobs;
  art. 190, p. 172: 54 months to C2 in the travel firms.
- Art. 114, p. 121: the increments are of "tutto il personale"; art. 43, p. 77:
  the apprentices have "i medesimi trattamenti normativi" of the qualified
  workers.  Hired on 1 January 2023, one increment from January 2026: at C1,
  34.86; at C3 in a travel firm, art. 206, p. 177.
- Allegato 5, p. 308: "1 livello inferiore a quello in cui è inquadrata la
  mansione [...] per il primo e il secondo ciclo", at the destination from the
  third; at least four yearly cycles of four months, p. 307.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import PayrollEngineError
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.federturismo_cases import CCNL, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_HIRED = date(2023, 1, 1)


def _paid(
    level: str,
    track: str,
    months: int,
    *,
    subsector: str = "strutture_alberghiere",
    hired: date = date(2026, 1, 1),
    ends: date | None = None,
    seasons_months: int | None = None,
) -> tuple[Decimal, list[Decimal]]:
    """Return the base and the increments of September 2026.

    Returns:
        The two parts of the pay of the month.
    """
    result = run(
        9,
        subsector,
        hired=hired,
        employment={
            "level_code": level,
            "contract_type": Apprentice(
                months_elapsed=months,
                track=track,
                training_ends_on=ends,
                fixed_term=seasons_months is not None,
                programme_months=seasons_months,
                hired_on_unemployment_benefit=False,
            ),
        },
    )
    base = sum(
        (i.amount for i in result.pay_items if i.kind == "base_salary_earning"),
        Decimal(0),
    )
    return base, [i.amount for i in result.pay_items if "seniority" in i.kind]


@pytest.mark.parametrize(
    ("track", "base"),
    [
        ("professionalizzante_2_sotto", "1539.69"),
        ("professionalizzante_1_sotto", "1601.00"),
        ("professionalizzante_0_sotto", "1706.59"),
    ],
)
def test_the_apprentice_is_paid_the_level_of_the_contract(
    track: str, base: str
) -> None:
    """Destination C2, one track for each number of levels below."""
    assert _paid("C2", track, 8) == (Decimal(base), [])


def test_no_level_is_two_below_d1() -> None:
    """D2 alone is under it."""
    with pytest.raises(PayrollEngineError):
        _paid("D1", "professionalizzante_2_sotto", 8)
    assert _paid("D1", "professionalizzante_1_sotto", 8)[0] == Decimal("1422.88")


@pytest.mark.parametrize(
    ("ends", "base"), [(None, "1601.00"), (date(2026, 8, 31), "1706.59")]
)
def test_the_qualified_pay_starts_after_the_training(
    ends: date | None, base: str
) -> None:
    """The end of the training is stated by the employer."""
    assert _paid("C2", "professionalizzante_1_sotto", 36, ends=ends)[0] == Decimal(base)


@pytest.mark.parametrize(
    ("level", "track", "subsector", "expected"),
    [
        (
            "B2",
            "professionalizzante_1_sotto",
            "strutture_alberghiere",
            ("1808.30", "34.86"),
        ),
        (
            "B2",
            "professionalizzante_2_sotto",
            "strutture_alberghiere",
            ("1706.59", "33.05"),
        ),
        (
            "C2",
            "professionalizzante_1_sotto",
            "imprese_viaggi_turismo",
            ("1582.24", "32.54"),
        ),
    ],
)
def test_a_long_apprenticeship_matures_an_increment(
    level: str, track: str, subsector: str, expected: tuple[str, str]
) -> None:
    """The 45th month: three years of service at the level of classification."""
    base, increments = _paid(level, track, 44, subsector=subsector, hired=_HIRED)
    assert (str(base), [str(i) for i in increments]) == (expected[0], [expected[1]])


@pytest.mark.parametrize(
    ("months", "base"), [(0, "1601.00"), (7, "1601.00"), (8, "1706.59")]
)
def test_the_seasons_step_up_at_the_third(months: int, base: str) -> None:
    """Four seasons of four months: one level below for the first eight."""
    paid = _paid("C2", "cicli_stagionali", months, seasons_months=16)
    assert paid[0] == Decimal(base)


@pytest.mark.parametrize(
    ("track", "levels"),
    [
        ("professionalizzante_2_sotto", {"B2", "C1", "C2", "C3"}),
        ("professionalizzante_1_sotto", {"B2", "C1", "C2", "C3", "D1"}),
        ("professionalizzante_0_sotto", {"B2", "C1", "C2", "C3", "D1"}),
        ("cicli_stagionali", {"B2", "C1", "C2", "C3", "D1"}),
    ],
)
def test_the_levels_an_apprentice_can_reach(track: str, levels: set[str]) -> None:
    """Art. 40 bis."""
    tracks = {t.name: t for t in load_ccnl(CCNL).apprenticeship}
    assert set(tracks[track].destination_levels) == levels
