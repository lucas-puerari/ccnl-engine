"""Contractual exam days, separate from the statutory exam and study-hour rules."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.events import StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")


@pytest.mark.parametrize(
    ("week", "contract", "limit"),
    [(5, Permanent(), 8), (4, Permanent(), 7), (5, FixedTerm(planned_months=6), 4)],
    ids=["annual", "compressed-week", "six-month-term"],
)
def test_approved_exam_days_keep_monthly_pay_within_the_limit(
    week: int, contract: Permanent | FixedTerm, limit: int
) -> None:
    """PDF p. 74 Art. 50 c. 1 a grants eight days; p. 40 Art. 27 scales them.

    Entire March pay of 2076.58 + 76.92 + 20.77 = EUR 2174.27 is kept.
    Eight days become 8 x 4/5 = 6.4 (seven whole days, worker-favourable),
    or 8 x 181/365 = 3.967 (four) on the January to June fixed term (p. 75).
    """

    def run(before: int) -> PeriodResult:
        return commercio_run(
            StudyPermitEvent(
                date(2026, 3, 10),
                StudyPermitKind.EXAM_SELECTION,
                Decimal("7.2") if week == 5 else Decimal(9),
                days_taken_before=before,
            ),
            ccnl_id="sanita-aran",
            level_code="PROFESSIONISTI",
            category=WorkerCategory.IMPIEGATO,
            roles=frozenset(),
            contract_type=contract,
            full_time_week_days=week,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )

    result = run(limit - 1)
    (decision,) = (d for d in result.decisions if "days_granted" in d.inputs)
    assert decision.inputs["days_granted"] == limit
    assert gross_before_public_tfr(result) == Decimal("2174.27")
    with pytest.raises(InvalidInputError, match="exceeds the paid grant"):
        run(limit)
