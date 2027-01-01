"""Monthless una tantum is requested only by a caller role in the current run."""

from decimal import Decimal

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run


def test_past_service_role_selects_exactly_one_amount() -> None:
    """EUR 111.70 is the teacher rate even if the current level is other staff."""
    role = frozenset({"school_2023_24_teacher_eligible"})
    requested = march_run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        WorkerCategory.IMPIEGATO,
        roles=role,
    )
    not_requested = march_run(
        "istruzione-ricerca-aran",
        "ASSISTENTE",
        WorkerCategory.IMPIEGATO,
        roles=frozenset(),
    )
    assert [i.amount for i in requested.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("111.70")
    ]
    assert not [i for i in not_requested.pay_items if i.item_id.endswith("_evt0")]
