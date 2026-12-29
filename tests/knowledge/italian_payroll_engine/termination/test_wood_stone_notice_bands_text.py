"""Notice at the boundary between the signed ladders.

The 2024 renewal, PDF pp. 5-6, art. 91 grants wood B and CS manual
workers two months, C through E manual workers one month, and F fifteen
days, starting on any day. Art. 99 grants stone levels 1 through 4 two
months, 5 and 6 one month, and 7 fifteen working days. Stone office
notice starts at the middle or end of a month. The 2014 text, PDF p. 69,
art. 86 gives wood CS through E office workers one month through five
years, one and a half months above five through ten, then two months.
Thus a 10 March 2026 notice starts on 11 March for a manual worker: one
month ends 10 April (31 calendar days), two end 10 May (61 days). An
office worker starts on 16 March: one month ends 15 April (31 days), one
and a half end 30 April (46 days), and two end 15 May (61 days).
"""

from datetime import date

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("sector", "level", "category", "hired", "days"),
    [
        ("legno", "CS", WorkerCategory.OPERAIO, date(2024, 1, 1), "61"),
        ("legno", "C", WorkerCategory.OPERAIO, date(2024, 1, 1), "31"),
        ("legno", "CS", WorkerCategory.IMPIEGATO, date(2016, 3, 10), "46"),
        ("lapidei", "4", WorkerCategory.OPERAIO, date(2024, 1, 1), "61"),
        ("lapidei", "6", WorkerCategory.OPERAIO, date(2024, 1, 1), "31"),
        ("lapidei", "4", WorkerCategory.IMPIEGATO, date(2024, 1, 1), "61"),
    ],
)
def test_notice_duration_by_sector_category_and_service(
    sector: str,
    level: str,
    category: WorkerCategory,
    hired: date,
    days: str,
) -> None:
    """The printed monthly bands determine the calendar interval."""
    due = decision(
        terminate(
            Leaver(_ID, level, hired, category, subsector=sector),
            date(2026, 3, 10),
        ),
        "notice_indemnity_due",
    )
    assert due.inputs["notice_days"] == days
