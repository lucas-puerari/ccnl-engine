"""Proprietari di fabbricati: the una tantum of 30 October 2025.

Table E, PDF p. 13 (page image): three equal installments in November 2025,
June 2026 and June 2027; A3 500.00, B4 493.75, C1 822.51, D3 529.15.
Art. 147 c. 4, p. 85: "riproporzionati sulla base della permanenza in servizio
[...] nel periodo 01/01/2023 - 31/10/2025 e sulla base dell'orario di lavoro
contrattuale"; "ai lavoratori in forza in ciascuna data di scadenza"; "non sono
utili ai fini del calcolo del TFR".  C. 5: after a "licenziamento [...] sarà
comunque dovuta l'intera somma [...] con eventuale saldo ancora dovuto da
liquidarsi unitamente alle competenze tutte di fine rapporto".

- Hired on 16 October 2024: sixteen days of October and twelve months, 13 of
  34: 500 x 13 / 34 = 191.18; on 18 October 2024, fourteen days: 176.47.
- Twenty hours of forty: 250.00.
- Dismissed in April 2026: 500 + 500 with the last pay; a resignation: none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_ALWAYS = EmploymentPeriod(date(2018, 1, 1))


def _run(
    level: str = "A3",
    month: int = 6,
    category: WorkerCategory = _OPERAIO,
    period: EmploymentPeriod = _ALWAYS,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    return commercio_run(
        ccnl_id="portieri-fabbricati-confedilizia",
        level_code=level,
        category=category,
        month=month,
        employment_period=period,
        **worker,
    )


def _paid(result: PeriodResult) -> Decimal:
    return sum((i.amount for i in result.pay_items if "_evt" in i.item_id), Decimal(0))


def _una_tantum_facts(result: PeriodResult) -> set[str | None]:
    return {b.detail for b in result.blockers if b.feature == "una_tantum"}


def _left(cause: TerminationCause | None) -> EmploymentPeriod:
    return EmploymentPeriod(date(2018, 1, 1), date(2026, 4, 30), ended_by=cause)


@pytest.mark.parametrize(
    ("level", "category", "paid"),
    [
        ("A3", _OPERAIO, "500.00"),
        ("B4", _OPERAIO, "493.75"),
        ("C1", _IMPIEGATO, "822.51"),
        ("D3", _IMPIEGATO, "529.15"),
    ],
)
def test_june_pays_the_installment(
    level: str, category: WorkerCategory, paid: str
) -> None:
    """Whole for a worker in service from January 2023, in June alone."""
    assert _paid(_run(level, category=category)) == Decimal(paid)
    assert _paid(_run(level, 5, category=category)) == 0


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2023, 1, 1), "500.00"),
        (date(2024, 10, 16), "191.18"),
        (date(2024, 10, 18), "176.47"),
        (date(2025, 11, 1), "0"),
    ],
)
def test_the_months_of_service(hired: date, paid: str) -> None:
    """The months from January 2023 to October 2025, over 34."""
    assert _paid(_run(period=EmploymentPeriod(hired))) == Decimal(paid)


def test_a_part_time_has_its_share() -> None:
    """Half the hours, half the installment."""
    half = WeeklyHours(Decimal(20))
    full = WeeklyHours(Decimal(40))
    result = _run(weekly_hours=half, full_time_weekly_hours=full)
    assert _paid(result) == Decimal("250.00")


def test_only_a_dismissal_pays_the_balance() -> None:
    """The last pay of April 2026 holds June 2026 and June 2027."""
    dismissed = _run(month=4, period=_left(TerminationCause.DISMISSAL))
    assert _paid(dismissed) == Decimal("1000.00")
    assert _paid(_run(month=4, period=_left(TerminationCause.RESIGNATION))) == 0


def test_an_exit_without_a_cause_asks_for_it() -> None:
    """The run pays no balance and names the fact, a stated cause does not."""
    unstated = _run(month=4, period=_left(None))
    assert _paid(unstated) == 0
    assert _una_tantum_facts(unstated) == {"ended_by"}
    stated = _run(month=4, period=_left(TerminationCause.RESIGNATION))
    assert _una_tantum_facts(stated) == set()


def test_the_end_of_a_fixed_term_is_no_dismissal() -> None:
    """It pays no balance, and no cause names it: none is asked."""
    ended = _run(month=4, period=_left(None), contract_type=FixedTerm())
    assert _paid(ended) == 0
    assert _una_tantum_facts(ended) == set()
