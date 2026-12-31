"""Area Sanità: what an absence without pay takes off a manager, by hand.

CCNL 23.1.2024 (pages of the PDF), kept by the CCNL of 27.2.2026 art. 3 c. 1:

- Art. 59 cc. 3-4 (p. 96): "le corrispondenti retribuzioni mensili" over 26 a day
  and over 156 an hour.
- Art. 27 c. 15 (p. 50): hours not made up take off "la proporzionale
  decurtazione della retribuzione e del trattamento economico accessorio, come
  determinato dall'art. 59".

In March 2026 a dirigente sanitario has 4,574.35 a month (including
565.09 for exclusivity), a medico 5,606.55.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_DAY = date(2026, 3, 2)
_SANITARIA = "dirigenza-sanitaria-area-sanita-aran"
_MEDICA = "dirigenza-sanitaria-medico-veterinaria-aran"


@pytest.mark.parametrize(
    ("ccnl", "hours", "days", "off"),
    [
        (_SANITARIA, "7.6", 1, "175.94"),
        (_SANITARIA, "38", 5, "879.68"),
        (_SANITARIA, "2", None, "58.65"),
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


@pytest.mark.census(_SANITARIA, _MEDICA)
@pytest.mark.parametrize(
    ("ccnl", "last", "deduction", "waiting", "top_up"),
    [
        (_SANITARIA, 2, "0", "0", "0"),
        (_SANITARIA, 3, "175.94", "175.94", "0"),
        (_SANITARIA, 5, "527.81", "527.81", "0"),
        (_SANITARIA, 6, "703.75", "527.81", "55.23"),
        (_MEDICA, 2, "0", "0", "0"),
        (_MEDICA, 3, "215.65", "215.65", "0"),
        (_MEDICA, 5, "646.92", "646.92", "0"),
        (_MEDICA, 6, "862.54", "646.92", "67.70"),
    ],
)
def test_health_manager_injury(
    ccnl: str, last: int, deduction: str, waiting: str, top_up: str
) -> None:
    """Art. 40, PDF p. 69; Art. 59, pp. 95-96: round the 1/26 per item.

    Day one: (3846.60 + 124.19 + 565.09 + 38.47) / 26 gives 175.94.
    On March 6 INAIL is 4574.35/156 x 38/6 x 13/12 x 60% = 120.71
    after rounding; the fourth day quota is 703.75 - 527.81 = 175.94.
    The employer pays the 55.23 difference.
    Medical: the items 3846.60, 728.15, 993.33 and 38.47 over 26 give
    147.95 + 28.01 + 38.21 + 1.48. On day four the insurer pays 5606.55/156
    x 38/6 x 13/12 x 60% = 147.95; 215.65 - 147.95 gives 67.70.
    """
    hours = WeeklyHours(Decimal(38))
    result = commercio_run(
        WorkInjuryEvent(_DAY, date(2026, 3, last)),
        ccnl_id=ccnl,
        level_code="DIRIGENTE",
        category=WorkerCategory.DIRIGENTE,
        weekly_hours=hours,
        full_time_weekly_hours=hours,
    )
    items = {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert items.get("abs", Decimal(0)) == Decimal(deduction)
    assert items.get("crnz", Decimal(0)) == Decimal(waiting)
    assert items.get("intg", Decimal(0)) == Decimal(top_up)


@pytest.mark.census(_SANITARIA, _MEDICA)
@pytest.mark.parametrize("ccnl", [_SANITARIA, _MEDICA])
def test_health_manager_injury_outer_cap(ccnl: str) -> None:
    """Art. 40 c. 1: the additional 18 months are the outer limit."""
    work_rules = load_ccnl(ccnl).work_rules
    assert work_rules is not None
    insured = work_rules.insured_absence
    assert insured is not None
    assert insured.injury is not None
    full, extended, stopped = insured.injury.integration_bands
    start = date(2023, 3, 2)
    assert (full.starts_on(start), full.rate) == (date(2023, 3, 6), Decimal(1))
    assert (extended.starts_on(start), extended.rate) == (
        date(2024, 9, 3),
        Decimal(1),
    )
    assert extended.open_point is not None
    assert (stopped.starts_on(start), stopped.rate) == (date(2026, 3, 3), Decimal(0))
