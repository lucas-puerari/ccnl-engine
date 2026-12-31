"""Direct checks of who pays the recall and which days carry no employer pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.recall.rules import (
    paid_directly,
    unpaid_days,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory

_OFFICE = WorkerCategory.IMPIEGATO
_EXECUTIVE = WorkerCategory.QUADRO
_MANUAL = WorkerCategory.OPERAIO


@pytest.mark.parametrize(
    ("category", "direct", "expected"),
    [
        (_OFFICE, (_OFFICE,), True),
        (_EXECUTIVE, (_OFFICE,), True),
        (_EXECUTIVE, (_EXECUTIVE,), True),
        (_MANUAL, (_OFFICE,), False),
        (_EXECUTIVE, (_MANUAL,), False),
        (_MANUAL, (), False),
    ],
)
def test_category_and_office_equivalence(
    category: WorkerCategory, direct: tuple[WorkerCategory, ...], *, expected: bool
) -> None:
    """The quadro inherits impiegato coverage, not arbitrary category coverage."""
    assert paid_directly(category, direct) is expected


@pytest.mark.parametrize(
    ("category", "configured", "days"),
    [
        (_OFFICE, "recall", (6, 7, 1, 2, 3)),
        (_EXECUTIVE, "recall", (6, 7, 1, 2, 3)),
        (_MANUAL, "recall", (6, 7)),
        (None, "recall", (6, 7)),
        (_OFFICE, "no_work", (6, 7)),
        (_OFFICE, "no_insured", (6, 7)),
        (_OFFICE, "no_recall", (6, 7)),
    ],
)
def test_unpaid_days_keep_calendar_endpoints(
    category: WorkerCategory | None,
    configured: str,
    days: tuple[int, ...],
) -> None:
    """Ordinary absences and non-events do not add unpaid days."""
    ccnl = load_ccnl("commercio-confcommercio")
    work = ccnl.work_rules
    assert work is not None
    if configured == "no_work":
        ccnl = ccnl.model_copy(update={"work_rules": None})
    elif configured != "recall":
        insured = work.insured_absence
        assert insured is not None
        work = work.model_copy(
            update={
                "insured_absence": None
                if configured == "no_insured"
                else insured.model_copy(update={"military_recall": None})
            }
        )
        ccnl = ccnl.model_copy(update={"work_rules": work})
    events = (
        AbsenceEvent(
            date(2026, 3, 6), Decimal(16), end_date=date(2026, 3, 7), no_pay_due=True
        ),
        object(),
        AbsenceEvent(date(2026, 3, 4), Decimal(1), suspends_accrual=True),
        MilitaryRecallEvent(date(2026, 3, 1), date(2026, 3, 3)),
    )
    assert unpaid_days(iter(events), ccnl, category) == [
        date(2026, 3, day) for day in days
    ]
