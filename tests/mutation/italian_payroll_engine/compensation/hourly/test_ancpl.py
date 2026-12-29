"""Operai and impiegati of the Edilizia cooperative CCNL (ANCPL).

CCNL text of 9 February 2000 and renewal of 24 June 2008.  The operai are
paid by the hour (Art. 51: the monthly elements over 173), with the 4.95%
riposi annui of Art. 46 bis in cash and the 18.5% of Art. 58 accrued with the
Cassa Edile, 14.2% of the base withheld from the net (Allegato C); both on
the paga base and the ex contingenza (Art. 64 point 3), not on the EDR.  The
impiegati are paid 14 months (Art. 96 and 97), the operai 12.

Level 3, March 2026: minimo 1,445.31, contingenza 519.54, EDR 10.33.  An
operaio of 173 hours: base of the percentages 1,445.31 + 519.54 = 1,964.85,
riposi 97.26, Cassa Edile 363.50, accrual 279.01.  Night work of 10 hours:
operaio 28% (Art. 59, 2008) 1,964.85 / 173 x 0.28 x 10 = 31.80; impiegato
level 6 34% (Art. 90) (2,043.34 + 530.98) / 173 x 0.34 x 10 = 50.59.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.category_months.rules import (
    with_category_months,
)
from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("edilizia-cooperative-ancpl"),
]

_CCNL = "edilizia-cooperative-ancpl"


def _employment(level: str, category: WorkerCategory) -> Employment:
    return Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=category,
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
    )


def _march(
    level: str, category: WorkerCategory, hours: Decimal | None = None
) -> PeriodResult:
    return regular_period(
        employment=_employment(level, category),
        month=3,
        current_year=employment_only(),
        ordinary_hours_worked=None if hours is None else ContributableHours(hours),
        events=(NightShiftEvent(date(2026, 3, 10), hours=Decimal(10)),),
    )


def _item(result: PeriodResult, prefix: str) -> Decimal:
    (item,) = [i for i in result.pay_items if i.item_id.startswith(prefix)]
    return item.amount


def _items(result: PeriodResult, prefix: str) -> list[str]:
    return [i.item_id for i in result.pay_items if i.item_id.startswith(prefix)]


def test_operaio_is_paid_the_riposi_and_the_cassa_edile() -> None:
    """173 hours: the table in full, riposi 97.26, Cassa Edile 363.50."""
    result = _march("3", WorkerCategory.OPERAIO, Decimal(173))

    assert _item(result, "base_salary_") == Decimal("1445.31")
    assert _item(result, "riposi_annui_") == Decimal("97.26")
    assert _item(result, "cassa_edile_2") == Decimal("363.50")
    assert _item(result, "cassa_edile_accrual_") == Decimal("279.01")


def test_impiegato_has_no_hourly_percentages() -> None:
    """The impiegato is paid by the month: no riposi, no Cassa Edile."""
    result = _march("6", WorkerCategory.IMPIEGATO)

    assert _item(result, "base_salary_") == Decimal("2043.34")
    assert not _items(result, "riposi_annui_")
    assert not _items(result, "cassa_edile")


@pytest.mark.parametrize(
    ("level", "category", "hours", "night"),
    [
        ("3", WorkerCategory.OPERAIO, Decimal(173), "31.80"),
        ("6", WorkerCategory.IMPIEGATO, None, "50.59"),
    ],
    ids=["operaio_28", "impiegato_34"],
)
def test_night_work_is_priced_by_category(
    level: str, category: WorkerCategory, hours: Decimal | None, night: str
) -> None:
    """Art. 59 pays the operai 28%, Art. 90 the impiegati 34%, without the EDR."""
    result = _march(level, category, hours)

    assert _item(result, "2026-03-regular_evt0") == Decimal(night)


@pytest.mark.parametrize(
    ("category", "months"),
    [
        (WorkerCategory.OPERAIO, Decimal(12)),
        (WorkerCategory.IMPIEGATO, Decimal(14)),
        (WorkerCategory.QUADRO, Decimal(14)),
        (None, Decimal(14)),
    ],
    ids=["operaio", "impiegato", "quadro", "not_stated"],
)
def test_monthly_payments_by_category(
    category: WorkerCategory | None, months: Decimal
) -> None:
    """Tredicesima and premio annuo for the impiegati; the operai via the Cassa."""
    ccnl = with_category_months(load_ccnl(_CCNL), category)

    assert ccnl.parameters.additional_months.value_at(date(2026, 3, 1)) == months
