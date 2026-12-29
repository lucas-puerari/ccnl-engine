"""Exposure status controls the two alternative statutory monthly amounts."""

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run


@pytest.mark.parametrize(
    ("agreement", "level"),
    [("universita-aran", "OPERATORE"), ("enti-ricerca-aran", "VIII")],
)
def test_continuous_wins_when_both_roles_are_reported(
    agreement: str, level: str
) -> None:
    """The continuous EUR 103.29 replaces partial EUR 25.82, not their sum."""
    result = march_run(
        agreement,
        level,
        WorkerCategory.IMPIEGATO,
        roles=frozenset({"radiation_continuous", "radiation_partial"}),
    )
    amounts = [i.amount for i in result.pay_items if "RADIATION_" in i.item_id]
    assert amounts == [Decimal("103.29")]


def test_unexposed_university_worker_gets_neither_amount() -> None:
    """A worker with no exposure receives EUR 0 rather than EUR 25.82."""
    result = march_run(
        "universita-aran",
        "OPERATORE",
        WorkerCategory.IMPIEGATO,
        roles=frozenset(),
    )
    assert not [i for i in result.pay_items if "RADIATION_" in i.item_id]
