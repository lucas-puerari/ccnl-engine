"""Area Meccanica artigianato: the month, the scatti, the thirteenth, the holidays.

EBNA print of 2026, PDF pages.

- Art. 28: the hour is the month over 173.  Arts. 57 and 64: five increments every
  two years, 21.72 at level 4.  Art. 24: a part time is paid by its hours.
- Arts. 29 bis and 29 ter: the thirteenth is a month of the "retribuzione globale di
  fatto", a twelfth for each month, a fraction past 15 days counting whole.
- Art. 18 bis: a holiday on a Sunday is a sixth of the week for the operai, a 26th of
  the month for the impiegati, the patron saint included; 4 November is kept on
  the first Sunday of the month.
- Art. 30 point XI and the article on the "maneggio di denaro": 30% and 6% of the
  minimum.

Level 4 in March 2026: 1,656.98, from November 1,676.98.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EarnedIncrements,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    HALF_TIME,
    METAL_CRAFTS,
    crafts_run,
    posted,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)


def _since(year: int, month: int, day: int = 1) -> EmploymentPeriod:
    return EmploymentPeriod(date(year, month, day))


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
@pytest.mark.parametrize(
    ("hired", "increments"),
    [
        ((2024, 4), "0"),
        ((2024, 3), "21.72"),
        ((2016, 3), "108.60"),
        ((1998, 1), "108.60"),
    ],
    ids=["two-years-less-a-month", "two-years", "ten-years", "28-years"],
)
def test_the_increments_of_two_years(
    hired: tuple[int, int], increments: str, category: WorkerCategory
) -> None:
    """21.72 every two years, five at most."""
    result = crafts_run(employment_period=_since(*hired), category=category)

    assert posted(result).get("seniority", Decimal(0)) == Decimal(increments)


def test_the_increments_of_who_was_there_in_1997() -> None:
    """Arts. 57 and 64 (p. 187): 119.82 at level 4 in June 2000, stated by the firm.

    Without the amount the run shows the 108.60 of the later staff and asks for it.
    """
    old = SeniorityFact(
        375,
        date(2026, 3, 1),
        SenioritySource.EMPLOYER_RECORDS,
        earned=EarnedIncrements(5, Decimal("119.82")),
    )
    period = _since(1994, 12)
    unknown = crafts_run(employment_period=period)

    assert "frozen_increments_unknown" in {i.code for i in unknown.issues}
    assert posted(crafts_run(employment_period=period, seniority=old))[
        "seniority"
    ] == Decimal("119.82")


@pytest.mark.parametrize(("hired", "asked"), [((1995, 11), True), ((1996, 1), False)])
def test_the_older_table_is_of_who_had_matured_an_increment(
    hired: tuple[int, int], *, asked: bool
) -> None:
    """P. 187: 'non hanno ancora maturato alla data del 27 novembre 1997'."""
    result = crafts_run(employment_period=_since(*hired))

    assert ("frozen_increments_unknown" in {i.code for i in result.issues}) is asked


@pytest.mark.parametrize(
    ("hired", "month", "increments"),
    [
        ((2024, 1), 1, "10.00"),
        ((2025, 3), 3, "10.00"),
        ((2025, 4), 3, "0"),
    ],
    ids=["before-2025", "two-years", "two-years-less-a-month"],
)
def test_the_increment_of_an_apprentice(
    hired: tuple[int, int], month: int, increments: str
) -> None:
    """Ten euro, whole, on the service from 1 January 2025: none before 2027."""
    period = _since(*hired)
    worker = Employment(
        ccnl_id=METAL_CRAFTS,
        level_code="4",
        category=_OPERAIO,
        contract_type=Apprentice(months_elapsed=26, track="operai"),
        employment_period=period,
        seniority=SeniorityFact.since(
            period.started_on, SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        roles=frozenset(),
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, month),
            payment_date=date(2027, month, 27),
            employment=worker,
            employer=EmployerProfile(
                headcount=Headcount(10), subsector="metalmeccanica"
            ),
        )
    )

    assert sum(amounts(result, "seniority"), Decimal(0)) == Decimal(increments)


@pytest.mark.parametrize(
    ("ended", "sector", "increments"),
    [
        (date(2023, 12, 31), "metalmeccanica", "21.72"),
        (date(2023, 12, 31), "orafi", "22.31"),
        (date(2024, 3, 31), "metalmeccanica", None),
        (date(2025, 6, 30), "metalmeccanica", None),
    ],
)
def test_the_increments_after_an_apprenticeship(
    ended: date, sector: str, increments: str | None
) -> None:
    """Art. 64 (p. 195) and art. 27 point 19 bis: hired in 2019, no month before.

    The service of the increments "decorrerà dal momento del passaggio in qualifica",
    from 1 January 2025 for who was in training then.
    """
    result = crafts_run(
        sector=sector,
        contract_type=Apprentice(60, track="operai", training_ends_on=ended),
        employment_period=_since(2019, 4),
    )

    assert posted(result).get("seniority") == (
        Decimal(increments) if increments else None
    )


def test_the_month_of_a_half_time() -> None:
    """1,722.14 x 20 / 40."""
    assert crafts_run(**HALF_TIME).period_gross == Decimal("861.07")


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
@pytest.mark.parametrize(
    ("worker", "paid"),
    [
        ({}, "1742.14"),
        ({"employment_period": _since(2026, 6, 15)}, "978.24"),
        ({"employment_period": _since(2026, 6, 16)}, "838.49"),
        (HALF_TIME, "871.07"),
    ],
    ids=["whole", "16-days-of-june", "15-days-of-june", "half-time"],
)
def test_the_thirteenth(
    worker: dict[str, Any], paid: str, category: WorkerCategory
) -> None:
    """1,676.98 + 65.16; 7 / 12 and 6 / 12 of 1,676.98 to a new hire."""
    result = crafts_run(month=12, run=_THIRTEENTH, category=category, **worker)

    assert result.period_gross == Decimal(paid)


def test_the_thirteenth_of_an_apprentice() -> None:
    """The fourth half year at 78%: 1,676.98 x 0.78."""
    result = crafts_run(
        month=12,
        run=_THIRTEENTH,
        contract_type=Apprentice(months_elapsed=20, track="operai"),
        employment_period=_since(2025, 4),
    )

    assert result.period_gross == Decimal("1308.04")


@pytest.mark.parametrize(
    ("month", "category", "patron", "gross"),
    [
        (10, _OPERAIO, "06-24", "1722.14"),
        (11, _OPERAIO, "06-24", "1876.41"),
        (11, _IMPIEGATO, "06-24", "1876.15"),
        (11, _OPERAIO, "11-08", "1943.54"),
        (11, _IMPIEGATO, "11-08", "1943.16"),
        (11, _OPERAIO, "11-01", "1943.54"),
        (11, _IMPIEGATO, "11-01", "1943.16"),
        (12, _OPERAIO, "12-08", "1822.70"),
        (12, _IMPIEGATO, "12-08", "1755.57"),
        (12, _OPERAIO, "12-07", "1755.57"),
    ],
    ids=[
        "san-francesco-is-not-in-the-list",
        "operaio",
        "impiegato",
        "operaio-patron",
        "impiegato-patron",
        "operaio-patron-on-the-same-sunday",
        "impiegato-patron-on-the-same-sunday",
        "operaio-patron-on-another-holiday",
        "impiegato-patron-on-another-holiday",
        "operaio-patron-on-a-monday",
    ],
)
def test_the_holidays_on_a_sunday(
    month: int, category: WorkerCategory, patron: str, gross: str
) -> None:
    """1 November 2026 is a Sunday and keeps 4 November: two quotas.

    An operaio 2 x 40 / 6 x 10.070173 = 134.27; an impiegato 2 x 1,742.14 / 26 =
    134.01; 67.13 and 67.01 more for a patron saint of Sunday 8 November, or of 1
    November itself.  On Tuesday 8 December the operaio has the pay of the saint
    (p. 109), "lo spostamento ... od il pagamento"; the impiegato another day.
    """
    result = crafts_run(
        month=month, category=category, firm={"patron_saint_day": patron}
    )

    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("role", "item", "paid"),
    [
        ("stesura_linee", "allowance_LINEE_ITINERANTI", "497.09"),
        ("maneggio_denaro", "allowance_MANEGGIO_DENARO", "99.42"),
    ],
)
def test_the_allowances_of_a_task(role: str, item: str, paid: str) -> None:
    """30% and 6% of 1,656.98, without the increments."""
    result = crafts_run(roles=frozenset({role}))

    assert posted(result)[item] == Decimal(paid)


def test_the_probation_has_the_minimum_of_the_level() -> None:
    """Art. 16: the month of the probation is paid as the others."""
    period = EmploymentPeriod(date(2026, 3, 1), probation_until=date(2026, 4, 30))

    assert crafts_run(employment_period=period).period_gross == Decimal("1656.98")
