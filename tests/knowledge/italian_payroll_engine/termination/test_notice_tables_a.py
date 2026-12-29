"""Notice lengths read from the signed agreements' termination articles."""

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause


@pytest.mark.parametrize(
    ("slug", "level", "service", "cause", "category", "expected"),
    [
        (
            "panificazione-assipan",
            "I",
            60,
            TerminationCause.DISMISSAL,
            WorkerCategory.IMPIEGATO,
            (0, 30),
        ),
        (
            "panificazione-assipan",
            "IIIA",
            61,
            TerminationCause.RESIGNATION,
            WorkerCategory.OPERAIO,
            (0, 15),
        ),
        (
            "panificazione-assipan",
            "VI",
            120,
            TerminationCause.DISMISSAL,
            WorkerCategory.OPERAIO,
            (0, 15),
        ),
        (
            "sanita-privata-aiop-aris",
            "A",
            60,
            TerminationCause.DISMISSAL,
            None,
            (0, 30),
        ),
        (
            "sanita-privata-aiop-aris",
            "DS4",
            61,
            TerminationCause.RESIGNATION,
            None,
            (0, 30),
        ),
        (
            "sanita-privata-aiop-aris",
            "E2",
            121,
            TerminationCause.DISMISSAL,
            None,
            (0, 30),
        ),
        (
            "marittimi-industria-armatoriale",
            "VIIQ",
            60,
            TerminationCause.DISMISSAL,
            None,
            (2, 0),
        ),
        (
            "marittimi-industria-armatoriale",
            "VIIQ",
            61,
            TerminationCause.RESIGNATION,
            None,
            (3, 0),
        ),
        (
            "marittimi-industria-armatoriale",
            "II",
            121,
            TerminationCause.DISMISSAL,
            None,
            (2, 0),
        ),
        (
            "cooperative-consorzi-agricoli",
            "1",
            60,
            TerminationCause.DISMISSAL,
            WorkerCategory.IMPIEGATO,
            (6, 0),
        ),
        (
            "cooperative-consorzi-agricoli",
            "2",
            61,
            TerminationCause.RESIGNATION,
            WorkerCategory.IMPIEGATO,
            (3, 0),
        ),
        (
            "cooperative-consorzi-agricoli",
            "np",
            121,
            TerminationCause.DISMISSAL,
            None,
            (2, 0),
        ),
    ],
)
def test_notice_table(
    slug: str,
    level: str,
    service: int,
    cause: TerminationCause,
    category: WorkerCategory | None,
    expected: tuple[int, int],
) -> None:
    """Check both sides of five years, including the open-ended schedules."""
    agreement = load_ccnl(slug)
    assert agreement.work_rules is not None
    notice = agreement.work_rules.notice
    assert notice is not None
    band = notice.band(level, cause, service, category)
    assert band is not None
    assert (band.months, band.days) == expected
