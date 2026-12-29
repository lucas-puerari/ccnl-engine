"""The ratei of a window that straddles two competence years.

Commercio level 4, hired 1 January 2026, absent for the whole of August
2026.  The quattordicesima of June 2027 accrues from July 2026 to June 2027:
passing the closing state of 2026 to the plan of 2027, August without pay leaves
eleven twelfths: five of 2026 (July, September to December) and six of 2027
(January to June), whatever the caller states of the suspension (art. 224).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import CurrentYearTaxFacts
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)


def _august(*, suspends: bool) -> AbsenceEvent:
    return AbsenceEvent(
        event_date=date(2026, 8, 1),
        end_date=date(2026, 8, 31),
        hours=Decimal(168),
        hourly_rate=Decimal(10),
        suspends_accrual=suspends,
    )


@pytest.mark.parametrize("suspends", [True, False])
def test_the_next_year_counts_the_absence_of_the_year_before(*, suspends: bool) -> None:
    """The 2026 state carries August into the 2027 quattordicesima."""
    engine = PayrollEngine.bundled()
    employment = commercio_l4()
    first = engine.calculate_competence_year(
        year(
            employment,
            periods={
                8: replace(RESIDENT_ALGHERO, events=(_august(suspends=suspends),))
            },
        )
    )
    state = first.next_opening_state
    window = next(
        w
        for w in state.accrual.extra_month_windows
        if w.kind is ExtraMonthKind.FOURTEENTH and w.payment_year == 2027
    )
    # July to December 2026: six months, August out.
    assert window.matured == 5
    assert window.liquidated == 0
    assert date(2026, 8, 15) in window.non_accruing_days

    second = engine.calculate_competence_year(
        replace(
            year(employment, opening_state=state),
            year=2027,
            current_year=CurrentYearTaxFacts.employment_only(2027, HIRED),
        )
    )
    fourteenth = next(
        r
        for r in second.period_results
        if r.run is not None and r.run.run_id == "2027-06-fourteenth"
    )
    (decision,) = [
        d for d in fourteenth.decisions if d.reason_code == "extra_month_ratei_counted"
    ]
    assert decision.inputs["months"] == "11"
    assert decision.inputs["window_start"] == "2026-07-01"
