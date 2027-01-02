"""Legno arredamento, art. 76 B (renewal of 2026, PDF p. 43): the first three days.

"Dal primo al terzo giorno: il 50% della normale retribuzione"; "per le malattie
di durata superiore a 9 giorni [...] il 100%"; the same "per i lavoratori che nel
precedente anno solare siano stati assenti per un numero massimo di 3 volte per
eventi dovuti a malattia e/o infortunio non sul lavoro".  Art. 95 (p. 46) repeats
it for the intermedi, the text of 2016 (p. 27) has it too.  Art. 111 pays the
impiegati in full.

AS1 in September 2026: 2,257.04 / 26 = 86.81 a day, three days 260.43, half of
them 130.21; June 2026: 2,162.04 / 26 x 3 = 249.47, half 124.73.  The parts of an
illness are split to add up to the pay it takes, so a cent may move between them.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")

_HIRED = date(2025, 1, 1)
_CENT = Decimal("0.01")
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _opening(absences: int, known: date | None = None) -> PeriodState:
    days = [date(2025, number, 10) for number in range(2, 2 + absences)]
    past = tuple(SicknessEpisode(f"past-{d.month}", d, d) for d in days)
    zero = PeriodState.zero()
    accrual = replace(zero.accrual, sickness_episodes=past, sickness_known_from=known)
    return replace(zero, accrual=accrual)


def _paid(
    first: date,
    last: date,
    opening: PeriodState,
    category: WorkerCategory | None = _OPERAIO,
    level: str = "AS1",
) -> tuple[Decimal, list[str], list[str]]:
    result = month(
        level,
        (first.year, first.month),
        SicknessEpisode("ill", first, last),
        hired=_HIRED,
        category=category,
        opening=opening,
        employment={"employment_period": EmploymentPeriod(_HIRED)},
    )
    (waiting,) = [i.amount for i in result.pay_items if i.item_id.endswith("_crnz")]
    codes = [n.code for n in result.notices]
    return waiting, codes, [str(b.detail) for b in result.blockers]


@pytest.mark.parametrize(
    ("first", "last", "absences", "amount"),
    [
        pytest.param((9, 7), (9, 11), 4, "130.21", id="five-days-after-four"),
        pytest.param((9, 7), (9, 11), 3, "260.43", id="five-days-after-three"),
        pytest.param((9, 7), (9, 15), 4, "130.21", id="nine-days-after-four"),
        pytest.param((9, 7), (9, 16), 4, "260.43", id="ten-days-after-four"),
        pytest.param((6, 8), (6, 12), 4, "124.73", id="before-the-renewal"),
    ],
)
def test_the_first_three_days(
    first: tuple[int, int], last: tuple[int, int], absences: int, amount: str
) -> None:
    """From Monday: three working days at 50% or at 100%."""
    paid, notices, _ = _paid(date(2026, *first), date(2026, *last), _opening(absences))

    assert abs(paid - Decimal(amount)) <= _CENT
    assert "sickness_previous_year_unknown" not in notices


def test_an_intermedio_has_the_days_of_the_operai() -> None:
    """Art. 95: no category stated at AC1, 2,333.39 / 26 x 3 x 50% = 134.62."""
    paid, _, _ = _paid(date(2026, 9, 7), date(2026, 9, 11), _opening(4), None, "AC1")

    assert abs(paid - Decimal("134.62")) <= _CENT


def test_the_impiegati_have_the_whole_pay() -> None:
    """Art. 111 has no such clause: 2,333.39 / 26 x 3 = 269.24."""
    paid, notices, _ = _paid(
        date(2026, 9, 7), date(2026, 9, 11), _opening(4), _IMPIEGATO, "AS2"
    )

    assert abs(paid - Decimal("269.24")) <= _CENT
    assert "sickness_previous_year_unknown" not in notices


def test_a_year_not_recorded_pays_the_whole_with_a_notice() -> None:
    """The history starts with 2026: 260.43, and a notice that stops nothing.

    Hired in 2025: the year not recorded cannot fill the 395 days of the
    comporto, which would ask for it.
    """
    days = date(2026, 9, 7), date(2026, 9, 11)

    paid, notices, blockers = _paid(*days, _opening(0, date(2026, 1, 1)))

    assert abs(paid - Decimal("260.43")) <= _CENT
    assert blockers == _paid(*days, _opening(0))[2]
    assert "sickness_previous_year_unknown" in notices


def test_a_caller_who_states_no_history_has_the_whole_and_the_notice() -> None:
    """An opening state of zero for a worker hired in 2025: 260.43."""
    paid, notices, _ = _paid(date(2026, 9, 7), date(2026, 9, 11), PeriodState.zero())

    assert abs(paid - Decimal("260.43")) <= _CENT
    assert "sickness_previous_year_unknown" in notices
