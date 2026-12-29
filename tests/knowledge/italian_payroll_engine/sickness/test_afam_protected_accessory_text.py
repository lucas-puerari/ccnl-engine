"""AFAM 2005 Art. 11(9) p. 11 and Art. 15(2) p. 15.

Assistant March 2026: 1,698.52 tabellare plus 126.98 CIA (2025-2027
Table D2 p. 32 and 2022-2024 Table D6 p. 65). Certified therapy or
recognized service cause retains both; six ordinary days lose CIA.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("afam-aran")


def _net(episode: SicknessEpisode) -> Decimal:
    result = commercio_run(
        episode,
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    sick = sum(
        (i.amount for i in result.pay_items if i.kind == "sickness_item"), Decimal(0)
    )
    cut = sum(
        (i.amount for i in result.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )
    return Decimal("1825.50") + sick - cut


@pytest.mark.parametrize("cause", ["ordinary", "therapy", "service"])
def test_ordinary_and_protected_sickness(cause: str) -> None:
    """The employer identifies certified therapy or recognized service cause."""
    first, last = date(2026, 3, 2), date(2026, 3, 7)
    episode = SicknessEpisode(
        cause,
        first,
        last,
        service_cause=True if cause == "service" else None,
        excluded_comporto_days=(
            tuple(date(2026, 3, d) for d in range(2, 8)) if cause == "therapy" else None
        ),
    )
    expected = Decimal("1825.50") if cause != "ordinary" else Decimal("1800.10")
    assert _net(episode) == expected
