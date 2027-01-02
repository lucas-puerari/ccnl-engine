"""Legno arredamento, the notice of an apprentice by the present level.

Text of 2016, art. 16 (PDF p. 32): "il periodo di preavviso e la relativa
indennità sostitutiva della categoria di appartenenza al momento della
risoluzione del rapporto di lavoro".  Art. 82 of 2010 (p. 119): 14 calendar
days at AE2 and AE3, 21 at AS1; art. 116 (p. 139) for the impiegati.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")

_END = date(2026, 9, 30)
_HIRED = date(2025, 3, 10)


@pytest.mark.parametrize(
    ("level", "category", "months", "amount"),
    [
        pytest.param("AS1", WorkerCategory.OPERAIO, 2, "1044.15", id="first-year"),
        pytest.param("AS1", WorkerCategory.OPERAIO, 18, "1092.75", id="second-year"),
        pytest.param("AS4", WorkerCategory.IMPIEGATO, 18, "3950.52", id="clerk"),
    ],
)
def test_the_notice_follows_the_level_of_the_period(
    level: str, category: WorkerCategory, months: int, amount: str
) -> None:
    """A dismissal on 30 September 2026, nothing worked.

    To AS1, first year at AE2: 2,065.36 x 13/12 x 14/30 = 1,044.15; second year
    at AE3: 2,161.48 x 13/12 x 14/30 = 1,092.75, where 21 days would be
    1,639.12.  To AS4, second year at AS3, a level of operai alone: the clerk
    has the month and a half of AC4, AC3, AS4 and AS2, 2,431.09 x 13/12 x 1.5 =
    3,950.52.
    """
    result = month(
        level,
        (2026, 9),
        NoticeIndemnityEvent(_END),
        hired=_HIRED,
        category=category,
        employment={
            "contract_type": Apprentice(
                months_elapsed=months, hired_on_unemployment_benefit=False
            ),
            "employment_period": EmploymentPeriod(
                _HIRED, _END, TerminationCause.DISMISSAL, just_cause=False
            ),
        },
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]

    assert paid == [Decimal(amount)]
