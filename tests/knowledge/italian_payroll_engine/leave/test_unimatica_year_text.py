"""Informatica PMI (Unimatica): the permits, the thirteenth and the Sunday holidays.

Art. 35 of the agreement of 9 July 2018, art. 40 of the printed edition of 2021
(p. 84): "n. 16 ore di riduzione dell'orario di lavoro" from 2020 and "32 ore su
base annua i riposi retribuiti a fronte delle festività abolite dalla legge
54/77".  Art. 27 (p. 46): the pay of a part time in proportion to the hours.

Thirteenth, a month for the impiegati (art. 80, p. 123), 169 hours for the operai
(art. 72, pp. 115-116): "tanti dodicesimi [...] quanti sono i mesi di servizio
prestato", "come mese intero la frazione di mese superiore a 15 giorni".

Arts. 67 and 76 (pp. 110-121): a holiday on a Sunday pays "1/26 della retribuzione
stessa"; 4 November "beneficerà del trattamento previsto per le festività che
coincidono con la domenica".

Level 5 in 2026: 2,065.18, and 40.29 of three scatti from January 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_HIRED = date(2020, 1, 1)
_CATEGORIES = pytest.mark.parametrize("category", [IMPIEGATO, OPERAIO])


def _run(
    month: int,
    category: WorkerCategory = IMPIEGATO,
    *,
    hired: date = _HIRED,
    hours: int = 39,
    thirteenth: bool = False,
) -> PeriodResult:
    return run(
        month,
        ccnl="informatica-pmi-unimatica",
        level="5",
        category=category,
        hired=hired,
        week=(hours, 39),
        thirteenth=thirteenth,
        roles=frozenset(),
        funds=frozenset({"enfea_salute", "bilateralita_confapi"}),
    )


def _lines(result: PeriodResult, *names: str) -> list[str]:
    return [
        str(i.amount) for i in result.pay_items if i.item_id.rsplit("_", 1)[0] in names
    ]


@pytest.mark.parametrize(
    ("hours", "rol", "former_holidays"),
    [
        pytest.param(39, "16.00", "32.00", id="full-time"),
        pytest.param(20, "8.21", "16.41", id="part-time"),
    ],
)
def test_the_permits_of_a_year(hours: int, rol: str, former_holidays: str) -> None:
    """The hours of a year, of which a month is a twelfth; 20 / 39 of them."""
    balances = _run(9, hours=hours).closing_state.accrual.leave.balances
    found = {b.bucket: round(b.accrued_twelfths, 2) for b in balances}

    assert found[LeaveBucket.ROL] == Decimal(rol)
    assert found[LeaveBucket.EX_FESTIVITA] == Decimal(former_holidays)


def test_a_part_time_has_its_share_of_the_month() -> None:
    """2,065.18 and 40.29 at 20 / 39, in the month and in the thirteenth."""
    paid = ["1059.07", "20.66"]

    assert _lines(_run(9, hours=20), "base_salary", "seniority") == paid
    assert (
        _lines(
            _run(12, hours=20, thirteenth=True),
            "base_salary",
            "seniority",
        )
        == paid
    )


@_CATEGORIES
@pytest.mark.parametrize(
    ("hired", "amounts"),
    [
        pytest.param(_HIRED, ["2065.18", "40.29"], id="whole-year"),
        pytest.param(date(2026, 3, 16), ["1720.98"], id="sixteen-days-of-march"),
        pytest.param(date(2026, 3, 17), ["1548.89"], id="fifteen-days-of-march"),
    ],
)
def test_the_thirteenth(
    category: WorkerCategory, hired: date, amounts: list[str]
) -> None:
    """A month of pay, ten twelfths and nine twelfths of it, for both categories."""
    found = _run(12, category, hired=hired, thirteenth=True)

    assert _lines(found, "base_salary", "seniority") == amounts


@_CATEGORIES
@pytest.mark.parametrize(
    ("month", "amounts"),
    [
        pytest.param(11, ["161.96"], id="all-saints-and-4-november"),
        pytest.param(12, [], id="december"),
    ],
)
def test_the_holidays_on_a_sunday(
    category: WorkerCategory, month: int, amounts: list[str]
) -> None:
    """1 November 2026 is a Sunday, on which 4 November is kept: 2,105.47 x 2 / 26."""
    found = _run(month, category)

    assert _lines(found, "sunday_holiday") == amounts
