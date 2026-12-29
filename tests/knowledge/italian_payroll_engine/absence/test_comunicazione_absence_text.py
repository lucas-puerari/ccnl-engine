"""Area comunicazione: the work injury, the maternity, the unpaid absence.

- Art. 62 b (2018, PDF p. 52): the operaio is topped up "a partire dal 1°
  giorno - fino a raggiungere la paga globale di fatto".
- Art. 69 (renewal of 2024, p. 18): the impiegato "non in prova", 100% for six
  months and, over six years of service, half for four more.
- Art. 44 (2018, p. 43): "fino a garantire il 100% della retribuzione di fatto
  netta" for the compulsory leave.
- Arts. 60 and 64 (pp. 52 and 54): the pay of the operai is by the hour, a day of
  the impiegati is a twenty-sixth.

Level 4, March 2026: 1,808.56, a day 69.56, an hour 10.4541.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    MaternityLeaveEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_BASE = InpsSicknessBase(Decimal("1808.56"), Decimal(0))


def _run(
    *events: WorkEvent,
    category: WorkerCategory,
    hired: date = date(2025, 1, 1),
    probation: date | None = date(2025, 2, 1),
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="comunicazione-artigianato-confartigianato",
        level_code="4",
        category=category,
        employment_period=EmploymentPeriod(hired, None, probation_until=probation),
        **worker,
    )


def _paid(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0" in i.item_id
    }


@pytest.mark.parametrize(
    "probation",
    [date(2025, 2, 1), date(2026, 5, 1)],
    ids=["after-the-probation", "in-the-probation"],
)
@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO, WorkerCategory.QUADRO])
def test_an_injury_is_topped_up_to_the_whole_pay(
    category: WorkerCategory, probation: date
) -> None:
    """2 to 31 March: three waiting days whole, then what INAIL does not pay.

    In the probation too, quadri included (arts. 21 and 23, p. 19 of the whole text
    of 2024).
    """
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31))

    assert _paid(_run(injury, category=category, probation=probation)) == {
        "abs": Decimal("1739.00"),
        "crnz": Decimal("208.68"),
        "intg": Decimal("352.49"),
    }


@pytest.mark.parametrize(
    ("category", "hired", "topped"),
    [
        (_OPERAIO, date(2025, 1, 1), True),
        (_IMPIEGATO, date(2025, 1, 1), False),
        (_IMPIEGATO, date(2015, 1, 1), False),
    ],
    ids=["operaio", "impiegato", "impiegato-ten-years"],
)
def test_the_eighth_month_of_an_injury(
    category: WorkerCategory, hired: date, *, topped: bool
) -> None:
    """INAIL pays 75% of the day: over the half of the impiegato of ten years."""
    injury = WorkInjuryEvent(date(2025, 8, 1), date(2026, 3, 31))

    paid = _paid(_run(injury, category=category, hired=hired))

    assert (paid.get("intg", Decimal(0)) > 0) is topped


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
def test_the_maternity_reaches_the_net_pay(category: WorkerCategory) -> None:
    """1,808.56 - 1,619.67 / 0.9056 = 20.06 beside INPS.

    The divisor is 1 - 0.0919 INPS - 0.0025 FSBA (20 employees).
    """
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31), _BASE)

    paid = _paid(_run(leave, category=category))

    assert paid["inps"] == Decimal("1619.67")
    assert paid["intg"] == Decimal("20.06")


@pytest.mark.parametrize(
    ("category", "hours", "days", "deducted"),
    [
        (_OPERAIO, 8, 1, "83.63"),
        (_IMPIEGATO, 8, 1, "69.56"),
        (_OPERAIO, 80, 10, "836.33"),
        (_IMPIEGATO, 80, 10, "695.60"),
        (_OPERAIO, 3, None, "31.36"),
        (_IMPIEGATO, 3, None, "31.36"),
    ],
    ids=[
        "operaio-day",
        "impiegato-day",
        "operaio-two-weeks",
        "impiegato-two-weeks",
        "operaio-hours",
        "impiegato-hours",
    ],
)
def test_an_unpaid_absence(
    category: WorkerCategory, hours: int, days: int | None, deducted: str
) -> None:
    """8 x 10.4541 for the operaio, a twenty-sixth for the impiegato."""
    absence = AbsenceEvent(
        date(2026, 3, 9),
        Decimal(hours),
        end_date=date(2026, 3, 20) if days == 10 else None,
        working_days=days,
        suspends_accrual=False,
    )

    assert list(_paid(_run(absence, category=category)).values()) == [Decimal(deducted)]


@pytest.mark.parametrize(
    ("category", "gross"), [(_OPERAIO, "1003.59"), (_IMPIEGATO, "973.84")]
)
def test_a_month_begun_on_the_sixteenth(category: WorkerCategory, gross: str) -> None:
    """96 hours of 10.4541, or 14 twenty-sixths."""
    result = _run(category=category, hired=date(2026, 3, 16), probation=None)

    assert result.period_gross == Decimal(gross)
