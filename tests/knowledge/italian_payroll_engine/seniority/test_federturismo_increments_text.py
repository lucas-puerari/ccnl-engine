"""Industria turistica: the increments, and the extra months by twenty-sixths.

CCNL of 14 November 2016 (PDF pages).

- Art. 114, pp. 121-122: "A tutto il personale verranno riconosciuti sei scatti
  triennali"; "dal primo giorno del mese immediatamente successivo a quello in
  cui si compie il triennio"; A1 40,80, C2 33,05, D1 31,25; the service counts
  "successivamente al compimento del diciottesimo anno di età per il personale
  assunto a partire dal 1° giugno 1986"; after a promotion the earlier ones
  are recalculated at the next increment, "senza liquidazione di arretrati".
  Hired on 1 January 2020, two in 2026: 66.10; since 2000, all six: 198.30, and
  244.80 at A1.  Promoted from D1 in March 2026: 2 x 31.25 = 62.50.
- Art. 116, p. 123: the 13th; art. 117, p. 123: the 14th, "una mensilità della
  retribuzione in atto al 30 giugno", paid with July; a month worked in part
  gives "un ugual numero di 26mi di un rateo mensile".  Hired on 16 June 2026:
  thirteen worked days, 1,706.59 / 12 x 13 / 26 = 71.11.  Hired on 1 July, the
  13th is six twelfths, 853.30.
- Renewal of 21 December 2024, p. 26: "A decorrere dal 1° dicembre 2027, i
  periodi di congedo parentale saranno computati" in the 14th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.inputs import SeniorityPromotion
from tests.knowledge.italian_payroll_engine.federturismo_cases import CCNL, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")


def _increments(
    month: int,
    hired: date,
    *,
    level: str = "C2",
    born: date | None = None,
    promotion: SeniorityPromotion | None = None,
) -> Decimal:
    """Return the increments of a month of 2026.

    Returns:
        Their sum.
    """
    months = (2026 - hired.year) * 12 + month - hired.month
    fact = SeniorityFact(
        months,
        date(2026, month, 1),
        SenioritySource.EMPLOYER_RECORDS,
        promotion=promotion,
        birth_date=born,
    )
    result = run(
        month, hired=hired, employment={"level_code": level, "seniority": fact}
    )
    return sum(
        (i.amount for i in result.pay_items if "seniority" in i.kind), Decimal(0)
    )


@pytest.mark.parametrize(
    ("hired", "level", "expected"),
    [
        (date(2023, 10, 1), "C2", "0"),
        (date(2023, 9, 1), "C2", "33.05"),
        (date(2020, 1, 1), "C2", "66.10"),
        (date(2000, 1, 1), "C2", "198.30"),
        (date(2000, 1, 1), "A1", "244.80"),
    ],
)
def test_six_increments_of_three_years(hired: date, level: str, expected: str) -> None:
    """In September 2026."""
    assert _increments(9, hired, level=level) == Decimal(expected)


@pytest.mark.parametrize(
    ("month", "born", "expected"),
    [
        (3, date(2005, 3, 10), "0"),
        (4, date(2005, 3, 10), "33.05"),
        (3, date(2000, 3, 10), "33.05"),
    ],
)
def test_the_service_counts_from_the_eighteenth_birthday(
    month: int, born: date, expected: str
) -> None:
    """Hired on 1 September 2022 at seventeen: three years from 10 March 2023."""
    paid = _increments(month, date(2022, 9, 1), born=born)
    assert paid == Decimal(expected)


@pytest.mark.parametrize(
    ("promoted", "expected"),
    [(date(2026, 3, 1), "62.50"), (date(2025, 6, 1), "66.10")],
)
def test_a_promotion_reprices_at_the_next_increment(
    promoted: date, expected: str
) -> None:
    """The second increment matured in January 2026."""
    paid = _increments(
        9, date(2020, 1, 1), promotion=SeniorityPromotion(promoted, "D1")
    )
    assert paid == Decimal(expected)


@pytest.mark.parametrize(
    ("payroll", "hired", "expected"),
    [
        (PayrollRun.fourteenth(2026, 6), date(2025, 1, 1), "1706.59"),
        (PayrollRun.fourteenth(2026, 6), date(2026, 6, 16), "71.11"),
        (PayrollRun.thirteenth(2026, 12), date(2025, 1, 1), "1706.59"),
        (PayrollRun.thirteenth(2026, 12), date(2026, 7, 1), "853.30"),
    ],
)
def test_the_extra_months_mature_by_twenty_sixths(
    payroll: PayrollRun, hired: date, expected: str
) -> None:
    """Whole with twelve months, else the twelfths and the days."""
    result = run(payroll.month, payroll=payroll, hired=hired)
    assert result.period_gross == Decimal(expected)


def test_the_fourteenth_is_paid_in_july() -> None:
    """Art. 117: "con la retribuzione del mese di luglio"."""
    day = load_ccnl(CCNL).parameters.fourteenth_payment_day
    assert day is not None
    assert day.month == 7


def test_the_parental_leave_counts_in_the_fourteenth_from_december_2027() -> None:
    """The 13th counts it already."""
    accrual = load_ccnl(CCNL).parameters.parental_leave_accrual
    assert accrual is not None
    assert accrual.accrues_from == date(2027, 12, 1)
    assert [k.value for k in accrual.kinds] == ["fourteenth"]
