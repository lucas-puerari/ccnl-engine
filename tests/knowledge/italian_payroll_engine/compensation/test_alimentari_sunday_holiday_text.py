"""Alimentari arts. 30 and 34, PDF pp. 86 and 94: holidays on a Sunday.

Art. 34: "Nel solo caso in cui una delle giornate festive sopra indicate
cada di domenica ai lavoratori è dovuto, in aggiunta al normale trattamento
economico, un importo pari ad una quota giornaliera della retribuzione di
fatto.  Il predetto importo sarà determinato sulla base di 1/26 della
retribuzione mensile fissa."  4 November, celebrated on the first Sunday of
November (L. 54/1977 art. 1 c. 2), takes the same quota.

Two elements stay out of that pay: the IAR "incide esclusivamente su
tredicesima, quattordicesima e T.F.R." (art. 51 lett. D, p. 118) and the
element of art. 51 bis has "riflesso alcuno sugli istituti contrattuali"
(p. 119).

Level 3 operaio, 1566.16 + 522.32 + 10.33 = 2098.81: on Sunday 1 November
2026 both All Saints and the 4 November fall, two quotas of 2098.81 / 26 =
80.72, 161.45 together, with or without the 28.47 of art. 51 bis; December
2026 has no holiday on a Sunday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.inputs import EmploymentPeriod, Weekday
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("month", "premium", "paid"),
    [
        (11, True, [(Decimal("161.45"), Decimal(2))]),
        (11, False, [(Decimal("161.45"), Decimal(2))]),
        (12, True, []),
    ],
    ids=["all-saints-and-fourth-november", "with-art-51-bis", "december"],
)
def test_a_holiday_on_sunday_pays_a_26th(
    month: int, premium: bool, paid: list[tuple[Decimal, Decimal]]
) -> None:
    """One 26th of the fixed monthly pay for each holiday on a Sunday."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50), subsector="carni", second_level_premium=premium
            ),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="alimentari-federalimentare",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)

    assert [
        (i.amount, i.quantity)
        for i in result.pay_items
        if i.item_id.startswith("sunday_holiday_")
    ] == paid


@pytest.mark.census("alimentari-federalimentare")
def test_ordinary_sunday_with_compensatory_rest_pays_the_table_premium() -> None:
    """Art. 31 pp. 84-87: 8 x (1566.16 + 522.32) / 173 x 10% = €9.66."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50), subsector="carni"),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="alimentari-federalimentare",
            level_code="3",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            weekly_rest_day=Weekday.TUESDAY,
            events=(
                HolidayWorkEvent(
                    date(2026, 3, 8), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert [item.amount for item in result.pay_items if "_evt" in item.item_id] == [
        Decimal("9.66")
    ]
