"""Recall to arms of Metalmeccanica Federmeccanica.

Definitive text of 22 November 2025, Section four, Title VI, art. 6 (p. 164):
the rules of the CCNL "si intendono completate con quelle previste dalla legge
vigente".  L. 653/1940 art. 1: the whole pay for two months, then the pay above
the military treatment, with a twelfth of the thirteenth; the employer advances
it to operai and impiegati.

C3 with one scatto: 2,241.07 a month, 2,241.07 x 13 / 12 = 2,427.83 with the
twelfth.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MilitaryRecallEvent
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
    run,
)

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_LAST = date(2026, 10, 31)


@pytest.mark.parametrize("category", [OPERAIO, IMPIEGATO], ids=["operaio", "impiegato"])
def test_a_month_of_recall(category: object) -> None:
    """October: the indemnity in place of the pay, no ferie, the TFR kept."""
    event = MilitaryRecallEvent(date(2026, 10, 1), _LAST)
    result = run(10, event, category=category)  # type: ignore[arg-type]
    plain = run(10, category=category)  # type: ignore[arg-type]

    assert paid(result, "_abs") == Decimal("2241.07")
    assert paid(result, "_inps") == Decimal("2427.83")
    balances = result.closing_state.accrual.leave.balances
    assert [b.accrued for b in balances if b.bucket is LeaveBucket.FERIE] == [0]
    tfr = "tfr_2026-10-regular"
    assert paid(result, tfr) >= paid(plain, tfr)


def test_national_holiday_on_sunday_during_a_full_month_of_recall() -> None:
    """October 4: 2,241.07 / 26 rounds to 86.20, separate from the indemnity."""
    result = run(10, MilitaryRecallEvent(date(2026, 10, 1), _LAST))

    assert paid(result, "sunday_holiday_2026-10-regular") == Decimal("86.20")
    assert paid(result, "_inps") == Decimal("2427.83")


def test_the_days_after_two_months() -> None:
    """The third month: 2,427.83 less 1,500 of military pay, 927.83."""
    start = date(2026, 8, 1)
    result = run(10, MilitaryRecallEvent(start, _LAST, military_pay=Decimal(1500)))
    assert paid(result, "_inps") == Decimal("927.83")

    unknown = run(10, MilitaryRecallEvent(start, _LAST))
    assert "military_pay_unknown" in {issue.code for issue in unknown.issues}
