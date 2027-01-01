"""The increments of a worker who goes back to the level of the contract.

Two increments matured before 2026, the duties of a higher level for some days,
then the level of the contract again.  March 2026 has 26 days from Monday to
Saturday: 7 to the 9th, 10 to the 20th, 9 after it.

- Commercio art. 205, level 4 to 3, 20.66 and 21.95: the increments keep the old
  amount until the next one matures, 41.32 every month;
- Noleggio autobus art. 47 c. 5, B2 to B1, 29.57 and 30.36: "in cifra fissa",
  59.14; the third of 1 June 2026, inside a stretch to 20 July, is one of B1
  until the return, 59.14 + 30.36 = 89.50, then of B2, 3 x 29.57 = 88.71; July,
  17 days of 27 at B1, 56.35 + 32.86 = 89.21;
- Autoscuole art. 17 c. 5, 4 to 5, 16.01 and 18.59: 32.02;
- Federmeccanica art. 6, C3 to B1, 29.64 and 32.43: the new amount at once,
  59.28 x 7 / 26 + 64.86 x 10 / 26 + 59.28 x 9 / 26 = 61.43 in March, 59.28 after;
- Multiservizi art. 22, 4 to 5, "in vigore al momento della maturazione": 72.46 of
  September 2023 and 74.66 of September 2025, 147.12 in the stretch too.

Turismo art. 158 c. 6, "siano intervenuti passaggi", 4 to 3 to 2, 33.05 at level 4:
at 2 as at 3, and back to 4 or to 3, the two increments are of level 4, 66.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
)
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.facade import SeniorityEarning
from tests.integration.italian_payroll_engine.seniority.promotion.test_pilots import (
    _ENGINE,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

_TEN_DAYS = ((3, 10), (3, 21))


def _year(
    ccnl: str, since: date, level: str, *moves: tuple[tuple[int, int], str]
) -> dict[int, Decimal]:
    """Return the increments of each regular month of 2026.

    Returns:
        The amount by month; the extra months pay that of their month.
    """
    year = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=Permanent(),
                category=WorkerCategory.IMPIEGATO,
                employment_period=EmploymentPeriod(since),
                seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=fresh_tax_year(2026),
            employment_changes=tuple(
                EmploymentChange(date(2026, *day), level_code=code)
                for day, code in moves
            ),
        )
    )
    return {
        r.period_id.month: sum(
            (i.amount for i in r.pay_items if isinstance(i, SeniorityEarning)),
            Decimal(0),
        )
        for r in year.period_results
    }


@pytest.mark.parametrize(
    ("ccnl", "since", "levels", "march", "after"),
    [
        ("commercio-confcommercio", 2019, ("4", "3"), "41.32", "41.32"),
        ("noleggio-autobus-conducente-anav", 2021, ("B2", "B1"), "59.14", "59.14"),
        ("autoscuole-unasca", 2021, ("4", "5"), "32.02", "32.02"),
        ("metalmeccanico-federmeccanica", 2021, ("C3", "B1"), "61.43", "59.28"),
        ("multiservizi-anip", 2021, ("4", "5"), "147.12", "147.12"),
    ],
    ids=["at-the-next", "fixed", "fixed-to-a-maximum", "at-once", "own-month"],
)
def test_the_return_puts_back_the_increments_of_the_level(
    ccnl: str, since: int, levels: tuple[str, str], march: str, after: str
) -> None:
    """The higher level from 10 to 20 March, none matures in the year."""
    low, high = levels
    up, back = _TEN_DAYS
    months = _year(ccnl, date(since, 9, 1), low, (up, high), (back, low))

    assert months[3] == Decimal(march)
    assert {months[m] for m in range(4, 13)} == {Decimal(after)}


def test_an_increment_matured_in_the_stretch_goes_back_to_the_level() -> None:
    """The third on 1 June, at B1 until 20 July."""
    months = _year(
        "noleggio-autobus-conducente-anav",
        date(2020, 6, 1),
        "B2",
        ((3, 10), "B1"),
        ((7, 21), "B2"),
    )

    assert [months[m] for m in (5, 6, 7, 8, 12)] == [
        Decimal(a) for a in ("59.14", "89.50", "89.21", "88.71", "88.71")
    ]


def test_an_increment_matured_after_the_return_is_of_the_level() -> None:
    """The third on 1 August, four months after the stretch: 3 x 29.57."""
    up, back = _TEN_DAYS
    months = _year(
        "noleggio-autobus-conducente-anav",
        date(2020, 8, 1),
        "B2",
        (up, "B1"),
        (back, "B2"),
    )

    assert [months[m] for m in (7, 8)] == [Decimal("59.14"), Decimal("88.71")]


@pytest.mark.parametrize("back_to", ["4", "3"])
def test_a_return_after_two_levels(back_to: str) -> None:
    """4, 3 on 1 February, 2 on 1 March: back on the 20th to one or the other."""
    months = _year(
        "turismo-federalberghi",
        date(2019, 9, 1),
        "4",
        ((2, 1), "3"),
        ((3, 1), "2"),
        ((3, 20), back_to),
    )

    assert set(months.values()) == {Decimal("66.10")}
