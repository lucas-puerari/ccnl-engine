"""The workers of a CCNL whose fixed term owes the FPLS discontinuity regime."""

import pytest
from pydantic import ValidationError

from italian_payroll_engine.contribution.fpls.models import FplsDiscontinuousWorkers
from italian_payroll_engine.employment.category.models import WorkerCategory

_WORKERS = FplsDiscontinuousWorkers(
    categories=frozenset({WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO}),
    subsectors=frozenset({"distribuzione"}),
)


@pytest.mark.parametrize(
    ("category", "subsector", "admitted"),
    [
        (WorkerCategory.IMPIEGATO, "doppiaggio", True),
        (WorkerCategory.QUADRO, None, True),
        (WorkerCategory.OPERAIO, "distribuzione", True),
        (None, "distribuzione", True),
        (WorkerCategory.OPERAIO, "doppiaggio", False),
        (WorkerCategory.OPERAIO, None, False),
        (None, None, False),
        (None, "produzione", False),
    ],
)
def test_a_category_or_a_subsector_admits(
    category: WorkerCategory | None, subsector: str | None, *, admitted: bool
) -> None:
    """Either fact in its admitted set is enough; neither leaves the worker out."""
    assert _WORKERS.admits(category, subsector) is admitted


def test_a_mapping_admitting_nobody_is_rejected() -> None:
    """No category and no subsector would never admit anyone."""
    with pytest.raises(
        ValidationError, match="needs all_fixed_terms, categories or subsectors"
    ):
        FplsDiscontinuousWorkers()


@pytest.mark.parametrize(
    "workers",
    [
        FplsDiscontinuousWorkers(categories=frozenset({WorkerCategory.IMPIEGATO})),
        FplsDiscontinuousWorkers(subsectors=frozenset({"distribuzione"})),
        FplsDiscontinuousWorkers(all_fixed_terms=True),
    ],
)
def test_one_set_is_enough(workers: FplsDiscontinuousWorkers) -> None:
    """A mapping by category, by subsector or of all fixed terms is valid."""
    assert workers.provenance is None


@pytest.mark.parametrize("category", [None, *WorkerCategory])
def test_all_fixed_terms_admits_everyone(category: WorkerCategory | None) -> None:
    """Whatever the category and the subsector."""
    workers = FplsDiscontinuousWorkers(all_fixed_terms=True)
    assert workers.admits(category, None) is True
