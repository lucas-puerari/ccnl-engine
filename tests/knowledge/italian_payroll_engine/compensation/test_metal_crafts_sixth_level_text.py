"""Metalmeccanica artigianato, from the sixth level to the pay of the fifth.

Art. 17 A (EBNA print of 2026, PDF pp. 48-49): the former impiegati of the
sixth category "dopo un periodo di permanenza nella stessa di 12 mesi
comprensivi del periodo di prova, passeranno automaticamente al 5º livello
professionale"; the former operai "dopo 24 mesi di permanenza nella stessa
acquisiranno il livello retributivo della quinta categoria".  Arts. 57 and 64
(pp. 186, 195): the matured scatti are "rivalutat[i] sul minimo tabellare
della nuova categoria".

Minimi of the sixth and the fifth: 1498.88 and 1571.83 from July 2025,
1521.84 and 1595.91 from March 2026, 1540.21 and 1615.17 from November 2026.
A scatto is 18.40 at the sixth and 20.24 at the fifth, from the month after
the two years.  The month in which the 12 or 24 months are completed is paid
whole at the fifth.

- Impiegato hired on 16 March 2025: 12 months on 16 March 2026, a month at
  1595.91; February 2026 is still at 1498.88.
- Operaio hired on 16 November 2024: 24 months on 16 November 2026, a month
  at 1615.17; October is at 1521.84.  His first scatto comes in December:
  1615.17 + 20.24 = 1635.41.
- Operaio in service since 1 December 2022 and at the sixth since 16 November
  2024, with one scatto: 1521.84 + 18.40 = 1540.24 in October 2026 and
  1615.17 + 20.24 = 1635.41 in November.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_OP, _IMP = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_UNKNOWN = "entry_level_category_unknown"


def _run(
    category: WorkerCategory | None,
    hired: date | None,
    month: tuple[int, int],
    started: date | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(*month),
            payment_date=date(*month, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-artigianato",
                roles=frozenset(),
                level_code="6",
                category=category,
                contract_type=Permanent(),
                employment_period=(
                    None if hired is None else EmploymentPeriod(hired, None)
                ),
                seniority=(
                    None
                    if hired is None
                    else SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                level_started_on=started,
            ),
            employer=EmployerProfile(headcount=Headcount(8)),
        )
    )


def _paid(result: PeriodResult) -> tuple[Decimal, Decimal]:
    """Return the minimo and the scatti of the month.

    Returns:
        The two amounts.
    """
    base = [i.amount for i in result.pay_items if i.item_id.startswith("base_")]
    steps = [i.amount for i in result.pay_items if i.item_id.startswith("seniority")]
    return sum(base, Decimal(0)), sum(steps, Decimal(0))


@pytest.mark.parametrize(
    ("category", "hired", "month", "minimo", "scatti"),
    [
        (_IMP, date(2025, 3, 16), (2026, 2), "1498.88", "0"),
        (_IMP, date(2025, 3, 16), (2026, 3), "1595.91", "0"),
        (_OP, date(2025, 3, 16), (2026, 3), "1521.84", "0"),
        (_OP, date(2024, 11, 16), (2026, 10), "1521.84", "0"),
        (_OP, date(2024, 11, 16), (2026, 11), "1615.17", "0"),
        (_OP, date(2024, 11, 16), (2026, 12), "1615.17", "20.24"),
    ],
    ids=[
        "impiegato-eleven-months",
        "impiegato-twelve-months",
        "operaio-twelve-months",
        "operaio-twenty-three-months",
        "operaio-twenty-four-months",
        "operaio-first-scatto",
    ],
)
def test_the_fifth_level_comes_by_the_months(
    category: WorkerCategory,
    hired: date,
    month: tuple[int, int],
    minimo: str,
    scatti: str,
) -> None:
    """Twelve months for an impiegato and twenty-four for an operaio."""
    result = _run(category, hired, month)

    assert _paid(result) == (Decimal(minimo), Decimal(scatti))
    assert _UNKNOWN not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    ("month", "minimo", "scatti"),
    [((2026, 10), "1521.84", "18.40"), ((2026, 11), "1615.17", "20.24")],
    ids=["before", "after"],
)
def test_the_matured_scatti_take_the_amount_of_the_fifth(
    month: tuple[int, int], minimo: str, scatti: str
) -> None:
    """A scatto matured before the passage is worth 20.24 after it."""
    result = _run(_OP, date(2022, 12, 1), month, started=date(2024, 11, 16))

    assert _paid(result) == (Decimal(minimo), Decimal(scatti))


@pytest.mark.parametrize(
    ("hired", "month", "minimo", "asked"),
    [
        (date(2025, 11, 16), (2026, 10), "1521.84", False),
        (date(2025, 11, 16), (2026, 11), "1540.21", True),
        (date(2024, 11, 16), (2026, 10), "1521.84", True),
        (date(2024, 11, 16), (2026, 11), "1615.17", False),
    ],
    ids=["eleven-months", "twelve", "twenty-three", "twenty-four"],
)
def test_an_unknown_category_blocks_only_while_it_decides_the_pay(
    hired: date, month: tuple[int, int], minimo: str, asked: bool
) -> None:
    """Under 12 months both are at the sixth, from 24 both at the fifth."""
    result = _run(None, hired, month)

    assert _paid(result)[0] == Decimal(minimo)
    issues = {i.code: i for i in result.issues}
    assert (_UNKNOWN in issues) is asked
    if asked:
        assert issues[_UNKNOWN].fact == "category"


def test_an_unknown_start_blocks_the_level() -> None:
    """Without the hire and the start at the level the months are unknown."""
    result = _run(_OP, None, (2026, 11))

    assert _paid(result)[0] == Decimal("1540.21")
    assert "entry_level_start_unknown" in {i.code for i in result.issues}
