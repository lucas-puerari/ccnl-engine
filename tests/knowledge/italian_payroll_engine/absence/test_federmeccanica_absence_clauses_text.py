"""Federmeccanica 22 November 2025: disability days, violence leave, hours bank.

C3 with one scatto, 2,211.43 + 29.64 = 2,241.07 a month, / 26 = 86.1950 a day,
/ 173 = 12.954162 an hour.

Title VI art. 2 (p. 159), from 1 January 2026, past the comporto of a worker
with a certified disability: "ulteriori 30 giorni [...] fino a 3 anni", 45 to 6
years, 60 over, "fino al raggiungimento dell'80% della normale retribuzione".
An impiegato sick from 15 September 2025: the 274 days of the comporto
prolungato end on 15 June 2026, 13 working days at 80%, 896.43; with the
disability the whole of June is at 80%, 1,792.86.

Title VII art. 13 (p. 183): the leave for gender violence is of six paid
months, "fermo restando quanto stabilito per i primi 3 mesi" by the law.  Past
the 90 days of INPS ten days are whole, 861.95.

Title III art. 7, Banca ore (p. 122): "la maggiorazione onnicomprensiva pari al
50% di quella prevista".  Two weekday hours: paid 12.954162 x 2 x 1.25 = 32.39;
in the bank 12.954162 x 2 x 0.25 / 2 = 3.24, and two hours of PAR more.

Title VI art. 5 (pp. 163-164): from 2026 the first three days a year for the
sickness of a child of at most four years are paid "fino al raggiungimento
dell'80%".  A day of eight hours is 12.954162 x 8 = 103.63: 20.73 are lost.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    OvertimeEvent,
    SicknessEpisode,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
    run,
)

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")


@pytest.mark.parametrize(
    ("roles", "amount"),
    [
        pytest.param(frozenset({"certified_disability"}), "1792.86", id="disabled"),
        pytest.param(frozenset(), "896.43", id="not-disabled"),
    ],
)
def test_the_days_of_a_certified_disability(roles: frozenset[str], amount: str) -> None:
    """Thirty days past the 274th, from 16 June, at 80%."""
    episode = SicknessEpisode("S1", date(2025, 9, 15), date(2026, 6, 30))
    result = run(6, episode, category=IMPIEGATO, roles=roles)
    assert paid(result, "_abs") == Decimal("2241.07")
    assert paid(result, "_intg") == Decimal(amount)
    codes = {issue.code for issue in result.issues}
    assert ("sickness_beyond_comporto" in codes) is (not roles)


def test_the_fourth_month_of_the_leave() -> None:
    """Ten working days, 5 to 15 October, after ninety: whole, by the employer."""
    days = tuple(date(2026, 10, d) for d in (5, 6, 7, 8, 9, 10, 12, 13, 14, 15))
    event = GenderViolenceLeaveEvent(days=days, days_taken_before=Decimal(90))
    result = run(10, event)
    assert paid(result, "_abs") == paid(result, "_own") == Decimal("861.95")


def test_the_overtime_put_in_the_bank() -> None:
    """Half of the 25% now, the two hours among the permits."""

    def two_hours(*, banked: bool) -> tuple[Decimal, Decimal]:
        result = run(9, OvertimeEvent(date(2026, 9, 8), Decimal(2), banked=banked))
        balances = result.closing_state.accrual.leave.balances
        permits = sum(
            (b.accrued for b in balances if b.bucket is LeaveBucket.ROL), Decimal(0)
        )
        return paid(result, "_evt0"), permits

    at_once, rest = two_hours(banked=False), two_hours(banked=True)
    assert (at_once[0], rest[0]) == (Decimal("32.39"), Decimal("3.24"))
    assert round(rest[1] - at_once[1], 2) == Decimal(2)


def test_a_day_for_the_sickness_of_a_child() -> None:
    """20.73 deducted, the whole 103.63 without the reason."""

    def deducted(reason: str | None) -> Decimal:
        rate = Decimal("2241.07") / 173
        day = date(2026, 6, 9)
        event = AbsenceEvent(
            day,
            Decimal(8),
            rate,
            suspends_accrual=False,
            no_pay_due=False,
            reason=reason,
        )
        return paid(run(6, event), "_evt0")

    assert abs(deducted("child_sickness")) == Decimal("20.73")
    assert abs(deducted(None)) == Decimal("103.63")
