"""Area comunicazione: the leaves of a marriage, of study and of a recall.

Signed text of 27 February 2018, PDF pages.

- Art. 45 (p. 44): "15 giorni consecutivi di calendario", paid to the impiegati as
  the month and to the operai "in via anticipata ed è comprensivo dell'assegno INPS".
- Art. 10 (p. 10): "un massimo di 150 ore in un triennio, usufruibili anche in un
  solo anno".
- Art. 42 (p. 42): the recall, which "non risolve il rapporto di lavoro": the
  indemnity of the law, advanced by the employer.

Level 4 in March 2026: 1,808.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    InsuredPermitKind,
    MilitaryRecallEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_PAY = Decimal("1808.56")
_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("category", "refund"),
    [(WorkerCategory.OPERAIO, "486.92"), (WorkerCategory.IMPIEGATO, "0")],
)
def test_the_marriage_leave(category: WorkerCategory, refund: str) -> None:
    """The month is paid whole; INPS refunds 7 / 26 of it for an operaio."""
    days = tuple(date(2026, 3, day) for day in range(2, 17))
    result = artisan(
        DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE), category=category
    )

    assert paid(result, "_inps") == paid(result, "_abs") == Decimal(refund)
    assert result.period_gross - paid(result, "_inps") == _PAY


def test_the_hours_of_study() -> None:
    """150 hours are paid in the month, one more is refused."""
    study = StudyPermitKind.RIGHT_TO_STUDY
    result = artisan(StudyPermitEvent(_DAY, study, Decimal(150)))

    assert result.period_gross == _PAY
    with pytest.raises(InvalidInputError, match="150 left of the 150"):
        artisan(StudyPermitEvent(_DAY, study, Decimal(151)))


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
def test_a_month_of_recall(category: WorkerCategory) -> None:
    """The indemnity of INPS holds the twelfth of the tredicesima: x 13 / 12."""
    event = MilitaryRecallEvent(date(2026, 3, 1), date(2026, 3, 31))
    result = artisan(event, category=category)

    assert paid(result, "_abs") == _PAY
    assert paid(result, "_inps") == Decimal("1959.27")
