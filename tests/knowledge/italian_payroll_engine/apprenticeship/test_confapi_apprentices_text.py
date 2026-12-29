"""The three apprenticeships of Unionmeccanica-Confapi.

CCNL of 3 July 2017.  Minimi of 1 June 2026: 1 1,639.96, 2 1,811.11, 3
2,009.48, 4 2,096.58, 5 2,245.87; the EDR of 10.33 is paid apart.

Professionalising, art. 10 (pp. 45-48): three periods, two levels below the
destination, one level below, the destination; for level 5 of 36 months (12,
12, 12) or 30 (10, 10, 10), for level 3 of 24 (8, 8, 8).  Art. 10 (p. 49): 65%
of it counts for the scatti.

First level, art. 10 bis (pp. 50-52): of level 3, 10% for the training in the
firm and nothing for the school; the work at 55, 60, 65 and 70% by school year.
With 80, 20 and 60 of 160 hours, level 3 gives 2,009.48 x (20 x 0.10 + 60 x
share) / 160: 55% 439.57, 60% 477.25, 65% 514.93, 70% 552.61.  The certificate of
higher technical specialisation is 70%.  Four weeks of ferie, 30 days up to sixteen
years, and 40 hours of permits.  Half of it counts for the scatti.

Third level, art. 10 ter (p. 54): two levels below in the first half and
one in the second, one level below when it lasts twelve months at most, the
training in the firm at 10%: for level 5 (whole pay with the EDR 10.33) (2,009.48
+ 10.33 = 2,019.81) x 62 / 160 = 782.68 and (2,096.58 + 10.33) x 62 / 160 =
816.43, of which the minimo 778.67 and 812.42.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_DUAL = DualHours(school=Decimal(80), company_training=Decimal(20), work=Decimal(60))
_YOUNG = frozenset({"apprendista_primo_livello_fino_16_anni"})


def _minimo(contract: Apprentice, level: str = "5") -> Decimal:
    result = run(
        9,
        apprentice=contract,
        level=level,
        hired=date(2026, 1, 1),
        roles=frozenset(),
    )
    return paid(result, "base_salary_2026-09-regular")


@pytest.mark.parametrize(
    ("track", "level", "elapsed", "minimo"),
    [
        pytest.param("professionalizzante_36", "5", 11, "2009.48", id="36-first"),
        pytest.param("professionalizzante_36", "5", 12, "2096.58", id="36-second"),
        pytest.param("professionalizzante_36", "5", 24, "2245.87", id="36-third"),
        pytest.param("professionalizzante_30", "5", 9, "2009.48", id="30-first"),
        pytest.param("professionalizzante_30", "5", 10, "2096.58", id="30-second"),
        pytest.param("professionalizzante_30", "5", 20, "2245.87", id="30-third"),
        pytest.param("professionalizzante_24", "3", 7, "1639.96", id="24-first"),
        pytest.param("professionalizzante_24", "3", 8, "1811.11", id="24-second"),
        pytest.param("professionalizzante_24", "3", 16, "2009.48", id="24-third"),
    ],
)
def test_the_three_periods(track: str, level: str, elapsed: int, minimo: str) -> None:
    """Two levels below, one level below, the level of destination."""
    assert _minimo(Apprentice(elapsed, track=track), level) == Decimal(minimo)


@pytest.mark.parametrize(
    ("track", "year", "minimo"),
    [
        pytest.param("qualifica", 2, "439.57", id="qualifica-55"),
        pytest.param("qualifica", 3, "477.25", id="qualifica-60"),
        pytest.param("diploma", 4, "514.93", id="diploma-65"),
        pytest.param("diploma", 5, "552.61", id="diploma-70"),
        pytest.param("specializzazione_tecnica", None, "552.61", id="ifts-70"),
    ],
)
def test_the_first_level_by_school_year(
    track: str, year: int | None, minimo: str
) -> None:
    """The share of level 3 for the work, 10% for the training in the firm."""
    contract = Apprentice(
        8,
        track=track,
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        school_year=year,
        hours=_DUAL,
    )
    assert _minimo(contract) == Decimal(minimo)


@pytest.mark.parametrize(
    ("elapsed", "months", "minimo"),
    [
        pytest.param(8, 24, "778.67", id="first-half"),
        pytest.param(12, 24, "812.42", id="second-half"),
        pytest.param(5, 12, "812.42", id="one-year"),
    ],
)
def test_the_third_level(elapsed: int, months: int, minimo: str) -> None:
    """Two levels below, then one; one when it lasts a year."""
    contract = Apprentice(
        elapsed,
        programme=ApprenticeshipProgramme.THIRD_LEVEL,
        programme_months=months,
        hours=_DUAL,
    )
    assert _minimo(contract) == Decimal(minimo)


@pytest.mark.parametrize(
    ("roles", "ferie"),
    [
        pytest.param(frozenset[str](), 20, id="four-weeks"),
        pytest.param(_YOUNG, 30, id="up-to-sixteen-years"),
    ],
)
def test_the_leave_of_a_first_level_apprentice(
    roles: frozenset[str], ferie: int
) -> None:
    """A month: 40 / 12 hours of permits, 20 / 12 or 30 / 12 days of ferie."""
    contract = Apprentice(
        8,
        track="qualifica",
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        school_year=2,
        hours=_DUAL,
    )
    result = run(9, apprentice=contract, hired=date(2026, 1, 1), roles=roles)
    accrued = {
        b.bucket: b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
    }
    assert accrued == {LeaveBucket.FERIE: ferie, LeaveBucket.ROL: 40}


@pytest.mark.parametrize(
    ("months", "apprenticeship", "scatti"),
    [
        pytest.param(0, 36, "0", id="65-of-36-is-23"),
        pytest.param(1, 36, "29.64", id="65-of-36-and-one"),
        pytest.param(11 + 12, 0, "0", id="first-level-half-of-24-and-11"),
        pytest.param(12 + 12, 0, "29.64", id="first-level-half-of-24-and-12"),
    ],
)
def test_the_apprenticeship_in_the_scatti(
    months: int, apprenticeship: int, scatti: str
) -> None:
    """36 x 0.65 = 23.4; half of a first level goes in the months of service."""
    fact = SeniorityFact(
        months=months,
        as_of=date(2026, 9, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
        apprenticeship_months=apprenticeship,
    )
    result = run(9, seniority=fact, hired=date(2023, 1, 1))
    assert paid(result, "seniority_2026-09-regular") == Decimal(scatti)


@pytest.mark.parametrize(
    ("elapsed", "minimo"),
    [
        pytest.param(11, "2009.48", id="first-period"),
        pytest.param(23, "2096.58", id="second-period"),
    ],
)
def test_the_thirteenth_of_an_apprentice(elapsed: int, minimo: str) -> None:
    """Art. 10 (p. 48): 173 hours at the pay in force, with the EDR."""
    result = run(
        12,
        thirteenth=True,
        apprentice=Apprentice(elapsed, track="professionalizzante_36"),
        hired=date(2026, 1, 1),
    )
    assert result.period_gross == Decimal(minimo) + Decimal("10.33")
