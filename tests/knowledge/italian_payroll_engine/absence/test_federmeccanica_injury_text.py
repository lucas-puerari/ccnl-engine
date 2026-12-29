"""Federmeccanica 22 November 2025, Tit. VI art. 1 (PDF p. 156), the injury.

The top-up goes "fino al raggiungimento del normale trattamento economico
complessivo netto", by the third comma of art. 2 (p. 160): whole for 122, 153
or 214 days by seniority, then 80%, within the first comma of "Conservazione
del posto" (p. 158): 183, 274 or 365 days; past them INAIL alone.

C3 with one scatto: 2,187.90 until May 2026 (2,158.26 + 29.64), 2,241.07 from
June (2,211.43 + 29.64), a day is a 26th: 84.15 and 86.195.  INAIL pays 60%,
from the 91st day 75%, of the monthly pay / 173 x 40 / 6, each calendar day
from the fifth, x 13 / 12 for the 13th. It bears no contribution, so it
stands for the gross / 0.9051 (the worker's INPS rate is 9.49%). Injured on
2 March:

- March: three waiting days 252.45; 6-31 March, 26 x 54.8029 = 1,424.88
  of INAIL; 22 paid days: 1,851.30 - 1,424.88 / 0.9051 = 277.02;
- April: 2,187.90 - 1,644.09 / 0.9051 = 371.43, and Easter Monday, which
  art. 9 (p. 124) brings to "l'intera retribuzione globale", read as gross:
  the unrounded INAIL day / 0.9051 less that day = 5.75; total 377.18;
- June: 2,241.07 - 2,105.05 / 0.9051 is below zero: no top-up;
- the 80% runs from the 123rd day, 3 July: 1 and 2 July, 172.39 less
  140.34 / 0.9051 = 17.34; from the 3rd INAIL's 75% on seven days of six
  exceeds 80% of the gross, so it is not set against the first two days;
- in August 1,792.86 is below the 2,175.22 of INAIL, so only the holiday
  of 15 August is topped up: 86.20 - 70.17 = 16.03;
- the 183 days end on 1 September: past them "il lavoratore percepirà il normale
  trattamento assicurativo", from INAIL itself. The payslip holds one day of
  thirty, 2,105.05 / 30 without rounding the daily pay = 70.17.

Injured on 2 January, June is past the 122 days of two years of service and
within the 214 of seven.  With three scatti 2,300.35 a month, a day is 88.475
and INAIL at 75% 72.0243.  From 1 to 6 June, six paid days:

- whole: 530.85 - 432.15 / 0.9051 = 53.39;
- at 80%, 424.68, below INAIL: nothing.  2 June is a national holiday of letter
  a), which art. 9 does not bring to the whole pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

_INJURED = date(2026, 3, 2)


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize("category", [OPERAIO, IMPIEGATO], ids=["operaio", "impiegato"])
@pytest.mark.parametrize(
    ("month", "last", "inail", "top_up"),
    [
        (3, 31, "1424.88", "277.02"),
        (4, 30, "1644.09", "377.18"),
        (6, 30, "2105.05", "0"),
        (7, 31, "2175.22", "17.34"),
        (8, 31, "2175.22", "16.03"),
        (9, 30, "70.17", "0"),
    ],
    ids=["march", "april", "june", "july-to-80", "august-80", "september-past-183"],
)
def test_the_top_up_reaches_the_net_pay(
    category: WorkerCategory, month: int, last: int, inail: str, top_up: str
) -> None:
    """The same for an operaio and an impiegato: INAIL insures both."""
    injury = WorkInjuryEvent(_INJURED, date(2026, month, last))
    result = run(month, injury, category=category)

    assert paid(result, "_inail") == Decimal(inail)
    assert paid(result, "_intg") == Decimal(top_up)


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_the_waiting_days_are_paid_in_full() -> None:
    """3, 4 and 5 March, 3 x 84.15; the day of the injury stays in the pay."""
    result = run(3, WorkInjuryEvent(_INJURED, date(2026, 3, 31)))

    assert paid(result, "_crnz") == Decimal("252.45")


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_the_net_pay_of_a_whole_month_is_the_ordinary_one() -> None:
    """March, two cents apart for the rounding of the contributions."""
    injured = run(3, WorkInjuryEvent(_INJURED, date(2026, 3, 31)))

    assert abs(injured.period_net - run(3).period_net) <= Decimal("0.02")


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize(
    ("hired", "top_up"),
    [(date(2019, 1, 1), "53.39"), (date(2024, 1, 1), "0")],
    ids=["seven-years", "two-years"],
)
def test_the_whole_pay_lasts_by_seniority(hired: date, top_up: str) -> None:
    """1 to 6 June 2026, days 150 to 155 of the injury."""
    injury = WorkInjuryEvent(date(2026, 1, 2), date(2026, 6, 6))

    assert paid(run(6, injury, hired=hired), "_intg") == Decimal(top_up)
