"""AFAM teacher fine, CCNL 2018 Art. 101(3) p. 128 and 2010 Art. 12 p. 8."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("afam-aran")


def test_four_hours_of_teacher_pay_caps_the_fine() -> None:
    """Art. 101(3) p. 128: EUR (2523.41+90.56+231.28) / (324/12) * 4 = 421.52."""
    result = march_run(
        "afam-aran",
        "DOCENTE_PRIMA_FASCIA",
        WorkerCategory.IMPIEGATO,
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal(500)),
    )
    assert [
        item.amount for item in result.pay_items if "disciplinary_fine" in item.item_id
    ] == [Decimal("421.52")]
    assert "disciplinary_fine_derived_hour" in {issue.code for issue in result.issues}


def test_below_cap_preserves_actual_fine() -> None:
    """Art. 101(3) p. 128: EUR 100 is below the EUR 421.52 ceiling."""
    result = march_run(
        "afam-aran",
        "DOCENTE_PRIMA_FASCIA",
        WorkerCategory.IMPIEGATO,
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal(100)),
    )
    assert [
        item.amount for item in result.pay_items if "disciplinary_fine" in item.item_id
    ] == [Decimal(100)]
