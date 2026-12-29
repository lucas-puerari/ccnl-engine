"""Acconciatura: the leaves out of the seniority, and the ones the firm pays.

Renewal of 10 October 2022, PDF pages.

- Art. 46 (pp. 21-22), rehabilitation of a worker or of a relative, from drugs,
  alcohol or gambling: "non comporta alcun costo diretto, indiretto e differito per
  l'impresa e non sarà ritenuta utile ai fini di alcun trattamento contrattuale e di
  legge".
- Art. 59 (p. 22), personal leave: no cost, "incluso il trattamento di fine rapporto".

CCNL of 3 October 2011: art. 56 (pp. 49-50), training leave, "non è computabile
nell'anzianità di servizio".  Three days "retribuiti" for the illness of a relative
(art. 48) and for a bereavement (art. 49); a day for a gift of blood (art. 51); the
days of the exams (art. 55); 20 hours a year of training (art. 58); the hours of the
union officers (art. 8); thirty days for the cures of a disability (art. 53).  A
disciplinary suspension of three days at most, without pay (art. 42 d, p. 44).

By hand, level 3 with three increments, 1,495.25 a month: an hour 8.643064, a day
69.1445.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_REASONS = (
    "drug_rehabilitation",
    "alcohol_rehabilitation",
    "gambling_rehabilitation",
    "family_rehabilitation",
    "training_leave",
    "personal_leave",
)


def _run(*events: WorkEvent) -> PeriodResult:
    return commercio_run(
        *events,
        month=6,
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        full_time_week_days=5,
    )


def _june(reason: str, *, suspends: bool | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 6, 1),
        Decimal(8 * 22),
        end_date=date(2026, 6, 30),
        working_days=22,
        suspends_accrual=suspends,
        no_pay_due=True,
        reason=reason,
    )


def _off(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == "absence_deduction"]


@pytest.mark.parametrize("reason", _REASONS, ids=_REASONS)
def test_a_month_out_of_the_seniority(reason: str) -> None:
    """No pay, no thirteenth, no leave, no TFR; the caller cannot say otherwise."""
    result = _run(_june(reason))

    assert _off(result) == [Decimal("1495.25")]
    assert [m.months for m in result.extra_months] == [
        m.months - 1 for m in _run().extra_months
    ]
    assert [b.accrued for b in result.leave_balances if b.accrued] == []
    assert sum(amounts(result, "tfr"), Decimal(0)) == Decimal(0)
    with pytest.raises(InvalidInputError, match=reason):
        _run(_june(reason, suspends=False))


@pytest.mark.parametrize(
    ("hours", "days", "last", "deducted"),
    [
        (24, 3, 10, "207.43"),
        (8, 1, 8, "69.14"),
        (20, None, 10, "172.86"),
        (2, None, 8, "17.29"),
        (80, 10, 19, "691.45"),
    ],
    ids=[
        "relative-or-bereavement",
        "blood-or-exam",
        "training-twenty-hours",
        "union-officers",
        "cures-of-two-weeks",
    ],
)
def test_a_paid_leave_keeps_the_month_whole(
    hours: int, days: int | None, last: int, deducted: str
) -> None:
    """The month is paid whole; the same time without a right is deducted."""
    unpaid = AbsenceEvent(
        date(2026, 6, 8),
        Decimal(hours),
        end_date=date(2026, 6, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=True,
    )

    assert (_run().period_gross, _off(_run())) == (Decimal("1495.25"), [])
    assert _off(_run(unpaid)) == [Decimal(deducted)]


def test_a_disciplinary_suspension_takes_its_days_off() -> None:
    """Three days, 3 x 69.1445 = 207.43; the thirteenth goes on."""
    suspension = AbsenceEvent(
        date(2026, 6, 8),
        Decimal(24),
        end_date=date(2026, 6, 10),
        working_days=3,
        suspends_accrual=False,
        no_pay_due=True,
        reason="disciplinary_suspension",
    )
    result = _run(suspension)

    assert _off(result) == [Decimal("207.43")]
    assert result.extra_months == _run().extra_months
