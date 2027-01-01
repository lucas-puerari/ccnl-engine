"""The teacher's fine cannot exceed four fine-only derived hours."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run


def test_324_annual_hours_do_not_become_156_monthly_hours() -> None:
    """EUR 2,845.25 / (324/12) * 4 = EUR 421.52, never EUR 72.96."""
    result = march_run(
        "afam-aran",
        "DOCENTE_PRIMA_FASCIA",
        WorkerCategory.IMPIEGATO,
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal(500)),
    )
    fines = [i.amount for i in result.pay_items if "disciplinary_fine" in i.item_id]
    assert fines == [Decimal("421.52")]
    assert "disciplinary_fine_above_cap" in {i.code for i in result.issues}
