"""Area Sanità: what an absence without pay takes off a manager, by hand.

CCNL 23.1.2024 (pages of the PDF), kept by the CCNL of 27.2.2026 art. 3 c. 1:

- Art. 59 cc. 3-4 (p. 96): "le corrispondenti retribuzioni mensili" over 26 a day
  and over 156 an hour.
- Art. 27 c. 15 (p. 50): hours not made up take off "la proporzionale
  decurtazione della retribuzione e del trattamento economico accessorio, come
  determinato dall'art. 59".

In March 2026 a dirigente sanitario has 4,009.26 a month, a medico 5,606.55.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_DAY = date(2026, 3, 2)
_SANITARIA = "dirigenza-sanitaria-area-sanita-aran"
_MEDICA = "dirigenza-sanitaria-medico-veterinaria-aran"


@pytest.mark.parametrize(
    ("ccnl", "hours", "days", "off"),
    [
        (_SANITARIA, "7.6", 1, "154.20"),
        (_SANITARIA, "38", 5, "771.01"),
        (_SANITARIA, "2", None, "51.40"),
        (_MEDICA, "7.6", 1, "215.64"),
        (_MEDICA, "38", 5, "1078.18"),
        (_MEDICA, "2", None, "71.88"),
    ],
    ids=[
        f"{ccnl}-{name}"
        for ccnl in (_SANITARIA, _MEDICA)
        for name in ("a-day", "a-week", "two-hours")
    ],
)
def test_an_absence_takes_off_the_whole_pay(
    ccnl: str, hours: str, days: int | None, off: str
) -> None:
    """A twenty-sixth a day, a hundred and fifty-sixth an hour."""
    absence = AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=None if days is None else _DAY + timedelta(days=days - 1),
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
    )

    result = commercio_run(
        absence,
        ccnl_id=ccnl,
        level_code="DIRIGENTE",
        category=WorkerCategory.DIRIGENTE,
        month=3,
    )

    (item,) = (i for i in result.pay_items if i.kind == "absence_deduction")
    assert item.amount == Decimal(off)
