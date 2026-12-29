"""Who has the yearly welfare of the two metalworking CCNLs, and when.

Federmeccanica 22 November 2025, art. 17 (pp. 142-143), 250 euro: "i lavoratori,
superato il periodo di prova, in forza al 1° giugno di ciascun anno o
successivamente assunti entro il 31 dicembre", with "almeno tre mesi, anche non
consecutivi" in the year for a fixed term.  For 2026 alone it comes in February,
to who is in service on 1 February.  Confapi 3 July 2017, art. 52 (p. 126): "Hanno
diritto a quanto sopra i lavoratori, superato il periodo di prova, in forza al 1°
gennaio di ciascun anno o successivamente assunti entro il 31 dicembre"; 200 euro
"entro la fine del mese di febbraio" (26 May 2021, PDF p. 12).  The right is of 1
January and the month a term of the firm: who leaves in January has it at the end.

Out is who is "in aspettativa non retribuita né indennizzata" for the whole
period: a month cannot show it, so the amount stays, with a notice.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = [
    pytest.mark.census("metalmeccanico-federmeccanica"),
    pytest.mark.census("metalmeccanico-confapi"),
]

_LEVEL = {"metalmeccanico-federmeccanica": "C3", "metalmeccanico-confapi": "5"}
_AMOUNT = {
    "metalmeccanico-federmeccanica": Decimal(250),
    "metalmeccanico-confapi": Decimal(200),
}
_NOTICE = "welfare_charged_in_unpaid_leave"


def _months(ccnl: str, period: EmploymentPeriod, *, fixed: bool) -> dict[int, Decimal]:
    """Run each month of 2026 the worker is in service.

    Returns:
        The welfare of the months that give one.
    """
    first = 1 if period.started_on.year < 2026 else period.started_on.month
    end = period.ended_on
    last = 12 if end is None else end.month
    found = {
        month: paid(
            run(
                month,
                ccnl=ccnl,
                level=_LEVEL[ccnl],
                hired=period.started_on,
                ended=end,
                probation_until=period.probation_until,
                fixed_term=FixedTerm() if fixed else None,
            ),
            "_welfare",
        )
        for month in range(first, last + 1)
    }
    return {month: amount for month, amount in found.items() if amount}


@pytest.mark.parametrize("ccnl", sorted(_LEVEL))
@pytest.mark.parametrize(
    ("hired", "ended", "probation", "month"),
    [
        pytest.param((2026, 4, 1), None, None, 4, id="hired-in-april"),
        pytest.param((2026, 2, 15), None, None, 2, id="hired-in-february"),
        pytest.param((2025, 10, 1), None, (2026, 3, 31), 4, id="probation-to-march"),
        pytest.param(
            (2026, 11, 2), None, (2027, 1, 31), None, id="probation-past-the-year"
        ),
        pytest.param((2026, 4, 1), (2026, 9, 30), None, 4, id="term-of-six-months"),
        pytest.param((2026, 1, 1), (2026, 6, 30), None, 2, id="term-from-january"),
        pytest.param((2026, 2, 1), (2026, 3, 31), None, None, id="term-of-two-months"),
        pytest.param(
            (2025, 9, 1),
            (2026, 2, 28),
            None,
            None,
            id="two-months-of-an-older-term",
        ),
    ],
)
def test_who_is_given_the_welfare_and_when(
    hired: tuple[int, int, int],
    ended: tuple[int, int, int] | None,
    probation: tuple[int, int, int] | None,
    month: int | None,
    ccnl: str,
) -> None:
    """Once, whole, in February or in the month the right begins; or never."""
    period = EmploymentPeriod(
        date(*hired),
        None if ended is None else date(*ended),
        probation_until=None if probation is None else date(*probation),
    )
    expected = {} if month is None else {month: _AMOUNT[ccnl]}
    assert _months(ccnl, period, fixed=ended is not None) == expected


@pytest.mark.parametrize(
    ("ccnl", "expected"),
    [
        pytest.param("metalmeccanico-confapi", {1: Decimal(200)}, id="confapi"),
        pytest.param("metalmeccanico-federmeccanica", {}, id="federmeccanica"),
    ],
)
@pytest.mark.parametrize(
    ("hired", "ended", "probation"),
    [
        pytest.param((2020, 1, 1), (2026, 1, 20), None, id="gone"),
        pytest.param((2026, 1, 7), (2026, 1, 30), None, id="hired-and-gone"),
        pytest.param((2025, 11, 3), (2026, 1, 30), (2026, 1, 12), id="after-prova"),
    ],
)
def test_who_leaves_in_january(
    hired: tuple[int, int, int],
    ended: tuple[int, int, int],
    probation: tuple[int, int, int] | None,
    ccnl: str,
    expected: dict[int, Decimal],
) -> None:
    """Confapi: "in forza al 1° gennaio"; Federmeccanica of 2026: 1 February."""
    period = EmploymentPeriod(
        date(*hired),
        date(*ended),
        probation_until=None if probation is None else date(*probation),
    )
    assert _months(ccnl, period, fixed=False) == expected


@pytest.mark.parametrize("ccnl", sorted(_LEVEL))
@pytest.mark.parametrize(
    ("hired", "ended", "probation"),
    [
        pytest.param((2026, 3, 2), (2026, 4, 20), (2026, 4, 25), id="april"),
        pytest.param((2025, 11, 3), (2026, 2, 13), (2026, 2, 20), id="february"),
        pytest.param((2025, 11, 3), (2026, 1, 12), (2026, 1, 20), id="january"),
    ],
)
def test_who_leaves_during_the_probation_has_none(
    hired: tuple[int, int, int],
    ended: tuple[int, int, int],
    probation: tuple[int, int, int],
    ccnl: str,
) -> None:
    """The right is "superato il periodo di prova": gone before its last day."""
    period = EmploymentPeriod(
        date(*hired), date(*ended), probation_until=date(*probation)
    )
    assert _months(ccnl, period, fixed=False) == {}


def _unpaid_february() -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 2, 1),
        Decimal(160),
        end_date=date(2026, 2, 28),
        working_days=20,
        hourly_rate=Decimal(12),
        no_pay_due=True,
        suspends_accrual=True,
    )


@pytest.mark.parametrize("ccnl", sorted(_LEVEL))
def test_a_month_of_unpaid_leave_is_charged_with_a_notice(ccnl: str) -> None:
    """The amount stays; the notice says when it is not due and what to state."""
    result = run(2, _unpaid_february(), ccnl=ccnl, level=_LEVEL[ccnl])
    assert paid(result, "_welfare") == _AMOUNT[ccnl]
    (issue,) = (i for i in result.issues if i.code == _NOTICE)
    assert issue.blocks is False
    assert "Employment.funds_paid_this_year" in issue.message
    worked = run(2, ccnl=ccnl, level=_LEVEL[ccnl])
    assert _NOTICE not in {i.code for i in worked.issues}


@pytest.mark.parametrize("ccnl", sorted(_LEVEL))
def test_the_welfare_named_as_paid_is_left_out(ccnl: str) -> None:
    """Named as given, or not due, for the year: nothing, and no notice."""
    result = run(
        2,
        _unpaid_february(),
        ccnl=ccnl,
        level=_LEVEL[ccnl],
        funds_paid=frozenset({"flexible_benefits"}),
    )
    assert paid(result, "_welfare") == Decimal(0)
    assert _NOTICE not in {i.code for i in result.issues}
