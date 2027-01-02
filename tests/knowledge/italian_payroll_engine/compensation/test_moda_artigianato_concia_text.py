"""Concia artigianato: the level 3 super and what the sector has of its own.

Signed text of 16 July 2024 (PDF a42631366ff4): art. 1 (p. 8) gives the tanneries the
provisions of the chimica; of their own they have:

- a level 3s, 1,606.85, 1,648.28 from January 2025, 1,699.03 from October 2025 and
  1,768.42 from October 2026 (p. 71), with steps of 13.68 (art. 67, p. 90); the 5s of
  the chimica table is not in their classification (art. 31, pp. 58-63);
- apprentices of levels 4 to 7 in the first group, 3s in the second and 3 in the
  third (art. 68, p. 93);
- administrative apprentices "dal 7° al 3° (3° Super per gli impiegati)" (p. 92);
- the notice of an impiegato of level 3s, that of the fourth (art. 103, p. 122).
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.inputs import (
    Apprentice,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.termination.builders import length
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "tessile-moda-artigianato-confartigianato"
pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _gross(subsector: str, level: str, month: int = 3, **employment: object) -> str:
    result = run(
        "regular",
        month,
        ccnl=_AGREEMENT,
        employment={
            "level_code": level,
            "category": WorkerCategory.OPERAIO,
            "roles": frozenset(),
            **employment,
        },
        employer={
            "subsector": subsector,
            "contractual_funds": frozenset({"ebna", "sanarti"}),
        },
    )
    return str(result.period_gross)


@pytest.mark.parametrize(
    ("level", "month", "paid"),
    [
        ("3s", 9, "1699.03"),  # 49.57 more than the 1,649.46 of the third
        ("3s", 10, "1768.42"),
        ("3", 9, "1649.46"),
        ("4", 9, "1747.55"),
    ],
)
def test_the_pay_of_the_tanneries(level: str, month: int, paid: str) -> None:
    """The 3s stands between the third and the fourth of the chimica table."""
    assert _gross("concia", level, month) == paid


@pytest.mark.parametrize(
    ("subsector", "level"),
    [("chimica", "3s"), ("vetro", "3s"), ("concia", "5s"), ("concia", "6S")],
)
def test_a_level_of_another_sector_is_refused(subsector: str, level: str) -> None:
    """The 3s is "solo settore concia", the 5s of the steps "solo settore vetro"."""
    with pytest.raises(InvalidInputError, match="level"):
        _gross(subsector, level)


@pytest.mark.parametrize(
    ("since", "paid"),
    [
        (date(2019, 1, 1), "1740.07"),  # three steps, 41.04
        (date(2010, 1, 1), "1767.43"),  # five at most, 68.40
    ],
)
def test_the_steps_of_the_level_three_super(since: date, paid: str) -> None:
    """13.68 every two years on 1,699.03."""
    seniority = SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS)
    assert _gross("concia", "3s", seniority=seniority) == paid


@pytest.mark.parametrize(
    ("subsector", "level", "paid"),
    [
        ("concia", "4", "1485.42"),  # first group, 85% of 1,747.55
        ("chimica", "4", "1398.04"),  # second, 80%
        ("concia", "3s", "1359.22"),  # second, 80% of 1,699.03
        ("concia", "3", "1319.57"),  # third, 80% of 1,649.46
    ],
)
def test_the_apprentice_of_the_fifth_semester(
    subsector: str, level: str, paid: str
) -> None:
    """Twenty-five months in, by the groups of each sector."""
    contract = Apprentice(months_elapsed=25)
    assert _gross(subsector, level, contract_type=contract) == paid


@pytest.mark.parametrize(
    ("months", "operaio", "super_", "third"),
    [(59, 10, 45, 30), (60, 15, 75, 45), (120, 20, 90, 60)],
)
def test_the_notice_of_the_level_three_super(
    months: int, operaio: int, super_: int, third: int
) -> None:
    """The operai by service alone; an impiegato of the 3s as one of the fourth."""

    def days(level: str, category: WorkerCategory) -> tuple[int, int] | None:
        return length(
            _AGREEMENT,
            level,
            months,
            category,
            TerminationCause.DISMISSAL,
            subsector="concia",
        )

    assert days("3s", WorkerCategory.OPERAIO) == (0, operaio)
    assert days("3s", WorkerCategory.IMPIEGATO) == (0, super_)
    assert days("4", WorkerCategory.IMPIEGATO) == (0, super_)
    assert days("3", WorkerCategory.IMPIEGATO) == (0, third)


def _clerk(subsector: str, level: str) -> str:
    """Return the pay of an administrative apprentice after eighteen months.

    Returns:
        The gross pay of March 2026.
    """
    return _gross(
        subsector,
        level,
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(months_elapsed=18, track="impiegati_amministrativi"),
    )


@pytest.mark.parametrize(
    ("subsector", "level", "paid"),
    [
        ("concia", "3s", "1359.22"),  # 80% of 1,699.03
        ("concia", "4", "1398.04"),  # of 1,747.55
        ("chimica", "3", "1319.57"),  # of 1,649.46: "2° per gli impiegati"
    ],
)
def test_the_clerk_apprentices_of_the_tanneries_start_from_the_three_super(
    subsector: str, level: str, paid: str
) -> None:
    """Art. 68 p. 3 (p. 92), the fourth half-year at 80% (p. 95)."""
    assert _clerk(subsector, level) == paid


@pytest.mark.parametrize("level", ["3", "2"])
def test_no_clerk_apprentice_of_the_tanneries_goes_to_a_lower_level(level: str) -> None:
    """Of the clerks the third is not open, as it is to the operai."""
    with pytest.raises(OutOfScopeError, match="does not cover"):
        _clerk("concia", level)
