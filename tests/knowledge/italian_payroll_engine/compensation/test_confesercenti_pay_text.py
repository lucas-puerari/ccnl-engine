"""Confesercenti terziario: the pay of a month and the extra months (2026 text).

Signed text of 27 February 2026: contingenza of art. 210 (p. 148), scatti of
art. 209 (p. 147), increments of art. 217 (p. 150), terzo elemento of art. 219
(p. 151), indennità di cassa of art. 222 (p. 152), indennità di funzione of
art. 132 (p. 108); the scatti of the operatori di vendita are those of protocol 1
art. 14.  The minimi are those of the signed table of November 2025
(accordo integrativo 28 March 2024, p. 3).  A worker hired on 1 January 2020
has two scatti in March 2026; no provincial element is paid:

=====  ========  =======  ========  ====  ======  ========
level  minimo    conting  2 scatti  3rd   more    month
=====  ========  =======  ========  ====  ======  ========
Q      2,183.09  540.37   50.92     2.07  260.76  3,037.21
I      1,966.54  537.52   49.68     2.07          2,555.81
II     1,701.04  532.54   45.66     2.07          2,281.31
III    1,453.94  527.90   43.90     2.07          2,027.81
IV     1,257.46  524.22   41.32     2.07          1,825.07
V      1,136.07  521.94   40.60     2.07          1,700.68
VI     1,019.94  519.76   39.46     2.07          1,581.23
VII      873.22  517.51   38.94     2.07    5.16  1,436.90
OV1    1,187.00  530.04   31.00     2.07          1,750.11
OV2      994.96  526.11   28.92     2.07          1,552.06
=====  ========  =======  ========  ====  ======  ========

Arts. 224 and 225 (pp. 152-153): "tanti dodicesimi [...] quanti sono i mesi
interi di servizio prestato"; the 14th at the pay of 30 June.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("terziario-confesercenti")

_NO_PROVINCIAL = EmployerProfile(headcount=Headcount(20), provincial_pay_element=False)
_HALF: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def _gross(level: str = "IV", **facts: Any) -> Decimal:  # noqa: ANN401
    ccnl = "terziario-confesercenti"
    return commercio_run(ccnl_id=ccnl, level_code=level, **facts).period_gross


@pytest.mark.parametrize(
    ("level", "month"),
    [
        ("Q", "3037.21"),
        ("I", "2555.81"),
        ("II", "2281.31"),
        ("III", "2027.81"),
        ("IV", "1825.07"),
        ("V", "1700.68"),
        ("VI", "1581.23"),
        ("VII", "1436.90"),
        ("OV1", "1750.11"),
        ("OV2", "1552.06"),
    ],
)
def test_the_month_of_each_level(level: str, month: str) -> None:
    """Minimo, contingenza, scatti and the terzo elemento."""
    assert _gross(level, employer=_NO_PROVINCIAL) == Decimal(month)


def test_the_minimo_of_november() -> None:
    """Level IV: 35.00 more from 1 November 2026, 1,860.07.

    Art. 157 (pp. 119-120) adds a day, 1,860.07 / 26 = 71.54, for 1 November,
    a Sunday, and one for 4 November, kept on the first Sunday.
    """
    assert _gross(month=11, employer=_NO_PROVINCIAL) == Decimal("2003.15")


def test_a_part_timer_has_half_of_each_element() -> None:
    """Art. 88: 628.73 + 262.11 + 20.66 + 1.04."""
    assert _gross(employer=_NO_PROVINCIAL, **_HALF) == Decimal("912.54")


@pytest.mark.parametrize(
    ("week", "month"), [(None, "2003.15"), (_HALF, "1001.58")], ids=["full", "half"]
)
def test_the_holidays_on_a_sunday(week: dict[str, Any] | None, month: str) -> None:
    """Arts. 92 and 157: two twenty-sixths more, of the pay of the worker.

    Half of 1,860.07 is 930.04, and 930.04 x 2 / 26 = 71.54.
    """
    assert _gross(month=11, employer=_NO_PROVINCIAL, **(week or {})) == Decimal(month)


def test_the_cash_allowance_of_art_222() -> None:
    """5% of the minimo of level IV: 1,823.00 + 62.87."""
    assert _gross(roles=frozenset({"cassiere"})) == Decimal("1885.87")


@pytest.mark.parametrize(
    ("hired", "gross"),
    [(date(2020, 1, 1), "1858.00"), (date(2026, 4, 1), "1362.52")],
    ids=["twelve", "nine"],
)
def test_the_thirteenth(hired: date, gross: str) -> None:
    """December: 1,816.68 with 41.32 of scatti, or 969.35 + 393.17 for 9/12."""
    run, period = PayrollRun.thirteenth(2026, 12), EmploymentPeriod(hired, None)

    assert _gross(month=12, run=run, employment_period=period) == Decimal(gross)


@pytest.mark.parametrize(
    ("hired", "received", "gross"),
    [
        (date(2020, 1, 1), "0", "1823.00"),
        (date(2020, 1, 1), "600", "1223.00"),
        (date(2026, 1, 1), "0", "890.84"),
    ],
    ids=["twelve", "less-600-already-had", "six"],
)
def test_the_fourteenth(hired: date, received: str, gross: str) -> None:
    """The pay of June, less a month beyond the 13th already had (c. 4)."""
    assert _gross(
        month=6,
        run=PayrollRun.fourteenth(2026, 6),
        employment_period=EmploymentPeriod(hired, None),
        prior_extra_month_amount=Decimal(received),
    ) == Decimal(gross)


def test_the_thirteenth_of_a_part_timer() -> None:
    """Art. 99: half of 1,858.00."""
    run = PayrollRun.thirteenth(2026, 12)

    assert _gross(month=12, run=run, **_HALF) == Decimal("929.00")
