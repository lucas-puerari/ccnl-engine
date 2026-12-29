"""Hand-checked termination notice bands in the signed collective agreements."""

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause


@pytest.mark.parametrize(
    ("slug", "level", "service", "cause", "category", "expected"),
    [
        (
            "istituzioni-servizi-socio-assistenziali-anaste",
            "3S",
            60,
            TerminationCause.DISMISSAL,
            None,
            (0, 30),
        ),
        (
            "istituzioni-servizi-socio-assistenziali-anaste",
            "Q",
            61,
            TerminationCause.RESIGNATION,
            None,
            (0, 90),
        ),
        (
            "metalmeccanica-cooperative",
            "B2",
            60,
            TerminationCause.DISMISSAL,
            None,
            (2, 0),
        ),
        (
            "metalmeccanica-cooperative",
            "B2",
            61,
            TerminationCause.RESIGNATION,
            None,
            (3, 0),
        ),
        (
            "metalmeccanica-cooperative",
            "D1",
            120,
            TerminationCause.RESIGNATION,
            None,
            (0, 20),
        ),
        (
            "sistemazioni-idraulico-forestali-operai",
            "O5",
            120,
            TerminationCause.DISMISSAL,
            WorkerCategory.OPERAIO,
            (4, 0),
        ),
        (
            "sistemazioni-idraulico-forestali-operai",
            "O5",
            121,
            TerminationCause.RESIGNATION,
            WorkerCategory.OPERAIO,
            (2, 0),
        ),
        (
            "sistemazioni-idraulico-forestali-operai",
            "O2",
            121,
            TerminationCause.DISMISSAL,
            WorkerCategory.OPERAIO,
            (2, 0),
        ),
    ],
)
def test_notice_band(
    slug: str,
    level: str,
    service: int,
    cause: TerminationCause,
    category: WorkerCategory | None,
    expected: tuple[int, int],
) -> None:
    """Select the source-table notice at and across service-band boundaries."""
    work_rules = load_ccnl(slug).work_rules
    assert work_rules is not None
    notice = work_rules.notice
    assert notice is not None
    band = notice.band(level, cause, service, category)
    assert band is not None
    assert (band.months, band.days) == expected
