"""Area Tessile/Moda, Chimica/Ceramica artigianato: marriage and violence leaves.

Signed text of 16 July 2024 (PDF a42631366ff4):

- art. 64 (p. 86): the pay runs on, but an operaio or an apprentice of the textile
  area has "80 ore", "comprensivo dell'assegno Inps" of the operai;
- art. 84 bis (pp. 111-112): after the 90 days of the law a month "retribuito con
  un'indennità pari al 60% della retribuzione tabellare", with no effect on the
  other institutes.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InsuredPermitKind,
)
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _pay(
    subsector: str | None,
    month: int,
    category: WorkerCategory,
    *events: WorkEvent,
    **employment: object,
) -> PeriodResult:
    return run(
        "regular",
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        events=events,
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": category,
            **employment,
        },
        employer={"subsector": subsector},
    )


def _items(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.rsplit("_", 1)[-1]: str(i.amount)
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.parametrize(
    ("subsector", "category", "days", "inps"),
    [
        ("ceramica", WorkerCategory.OPERAIO, 16, "436.62"),  # 1,621.73 x 7 / 26
        (None, WorkerCategory.IMPIEGATO, 15, None),
    ],
)
def test_the_marriage_leave_keeps_the_month(
    subsector: str | None, category: WorkerCategory, days: int, inps: str | None
) -> None:
    """From 7 September 2026: the seven days of INPS are inside the pay."""
    leave = DisabilityPermitEvent(
        tuple(date(2026, 9, 7 + n) for n in range(days)),
        kind=InsuredPermitKind.MARRIAGE,
    )
    until = date(2026, 9, 7 if subsector == "ceramica" else 6)
    period = EmploymentPeriod(date(2026, 8, 1), probation_until=until)
    paid = _pay(subsector, 9, category, leave, employment_period=period)
    found = _items(paid)
    assert found == ({"abs": inps, "inps": inps} if inps else {})
    ordinary = _pay(subsector, 9, category).period_gross
    assert paid.period_gross - Decimal(inps or 0) == ordinary


@pytest.mark.parametrize(
    ("category", "until", "items"),
    [
        (WorkerCategory.IMPIEGATO, date(2026, 3, 7), {"unpaid": "775.52"}),
        (
            WorkerCategory.OPERAIO,
            date(2026, 3, 7),
            {"unpaid": "775.52", "inps": "417.59"},
        ),
        (WorkerCategory.IMPIEGATO, None, {}),
    ],
    ids=["clerk", "operaio", "unstated"],
)
def test_only_the_textile_area_requires_completed_probation(
    category: WorkerCategory, until: date | None, items: dict[str, str]
) -> None:
    """Art. 64 (p. 86), 'non in prova': 13/26 of 1,551.03 is 775.52.

    From 7 March: ten working days (80 hours), thirteen payable days. INPS
    still owes the operaio 7/26 of 1,551.03 = 417.59, so the loss is 357.93.
    """
    first = date(2026, 3, 7)
    leave = DisabilityPermitEvent(
        tuple(first + timedelta(n) for n in range(15)), kind=InsuredPermitKind.MARRIAGE
    )
    period = EmploymentPeriod(date(2026, 1, 1), probation_until=until)
    result = _pay(None, 3, category, leave, employment_period=period)

    assert _items(result) == items
    assert [
        issue.blocks
        for issue in result.issues
        if issue.code == "marriage_leave_probation_unknown"
    ] == ([False] if until is None else [])


@pytest.mark.parametrize(
    ("first", "beyond"),
    [
        (date(2026, 9, 7), "71.72"),  # a Monday: eleven working days, 88 hours
        (date(2026, 9, 5), None),  # a Saturday: ten
        (date(2026, 6, 1), None),  # a Monday, with 2 June in it
    ],
)
def test_the_marriage_leave_of_an_operaio_is_eighty_hours(
    first: date, beyond: str | None
) -> None:
    """Art. 64: "pagamento di 80 ore", eight less are 8 / 173 of 1,551.03.

    The allowance of INPS, 1,551.03 x 7 / 26, is inside them.
    """
    leave = DisabilityPermitEvent(
        tuple(first + timedelta(n) for n in range(15)), kind=InsuredPermitKind.MARRIAGE
    )
    paid = _pay(None, first.month, WorkerCategory.OPERAIO, leave)
    found = {"abs": "417.59", "inps": "417.59"}
    assert _items(paid) == ({**found, "unpaid": beyond} if beyond else found)


@pytest.mark.parametrize(("month", "beyond"), [(9, {}), (10, {"unpaid": "74.27"})])
def test_the_hours_beyond_eighty_fall_in_the_last_month(
    month: int, beyond: dict[str, str]
) -> None:
    """From 21 September, eight and three working days: 8 / 173 of 1,606.03."""
    first = date(2026, 9, 21)
    leave = DisabilityPermitEvent(
        tuple(first + timedelta(n) for n in range(15)), kind=InsuredPermitKind.MARRIAGE
    )
    found = _items(_pay(None, month, WorkerCategory.OPERAIO, leave))
    assert {k: v for k, v in found.items() if k == "unpaid"} == beyond


def test_an_apprentice_clerk_has_eighty_hours() -> None:
    """Art. 64 names "l'operaio e l'apprendista": 8 / 173 of 90% of 1,551.03, 64.55."""
    leave = DisabilityPermitEvent(
        tuple(date(2026, 9, 7 + n) for n in range(15)), kind=InsuredPermitKind.MARRIAGE
    )
    contract = Apprentice(months_elapsed=30, track="impiegati_amministrativi")
    paid = _pay(None, 9, WorkerCategory.IMPIEGATO, leave, contract_type=contract)
    assert _items(paid) == {"unpaid": "64.55"}


@pytest.mark.parametrize(
    ("subsector", "paid"),
    [(None, "963.62"), ("ceramica", "1008.48")],  # 1,606.03 and 1,680.80 x 60%
)
def test_the_month_after_the_ninety_days(subsector: str | None, paid: str) -> None:
    """The whole of October 2026; a day of November is of the unpaid leave."""
    october = tuple(
        day for n in range(1, 32) if (day := date(2026, 10, n)).weekday() < 5
    )

    def leave(month: int, *more: date) -> PeriodResult:
        event = GenderViolenceLeaveEvent(
            days=(*october, *more), days_taken_before=Decimal(90)
        )
        return _pay(subsector, month, WorkerCategory.IMPIEGATO, event)

    assert _items(leave(10))["own"] == paid
    with pytest.raises(InvalidInputError, match="no one pays it"):
        leave(11, date(2026, 11, 2))
