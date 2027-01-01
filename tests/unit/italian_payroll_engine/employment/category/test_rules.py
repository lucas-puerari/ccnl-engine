"""Worker category resolution for a level with a fixed category."""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.category.rules import resolve_worker_category
from italian_payroll_engine.errors import InvalidInputError


@pytest.mark.parametrize(
    ("level_codes", "guidance"),
    [
        pytest.param(
            ("Q", "1", "2"),
            "state 'quadro', or a level of 'impiegato' (1, 2)",
            id="open-levels-are-alternatives",
        ),
        pytest.param(("Q",), "state 'quadro'", id="no-compatible-level"),
    ],
)
def test_category_conflict_reports_the_available_corrections(
    level_codes: tuple[str, ...], guidance: str
) -> None:
    """The refusal names the fixed category and only offers compatible levels."""
    contract = load_ccnl("commercio-confcommercio")
    level = contract.level_by_code("Q")
    contract = contract.model_copy(
        update={"levels": tuple(contract.level_by_code(code) for code in level_codes)}
    )

    with pytest.raises(InvalidInputError) as refused:
        resolve_worker_category(contract, level, WorkerCategory.IMPIEGATO)

    assert refused.value.feature == "worker_category"
    assert str(refused.value).endswith(f"reserved to category 'quadro': {guidance}")
