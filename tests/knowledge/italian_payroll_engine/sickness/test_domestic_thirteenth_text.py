"""The tredicesima of a domestic worker in a sickness longer than the comporto.

CCNL lavoro domestico of 28 October 2025, art. 39 c. 3: "matura anche durante
le assenze per malattia, infortunio sul lavoro, malattia professionale e
maternità, nei limiti del periodo di conservazione del posto".  Art. 27 c. 4
keeps the job for 10, 45 or 180 days by seniority.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.inputs import PeriodState

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"
_LAST = date(2026, 3, 31)


def _run(
    ccnl_id: str,
    month: int,
    seniority: tuple[int, date],
    *events: WorkEvent,
    opening: PeriodState | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    return domestic_month(
        ccnl_id,
        "BS",
        month,
        *events,
        period=EmploymentPeriod(date(2025, 1, 1)),
        seniority=SeniorityFact(*seniority, SenioritySource.PAYSLIP),
        roles=frozenset(),
        paid_hours=Decimal(0),
        opening=opening,
        run=run,
    )


def _matured(result: PeriodResult) -> Decimal:
    (window,) = result.closing_state.accrual.extra_month_windows
    return window.matured


@pytest.mark.parametrize(
    ("ccnl_id", "months", "ill_from", "matured"),
    [
        (ccnl_id, months, ill_from, matured)
        for ccnl_id in (_LIVE_IN, _REDUCED, _HOURLY)
        for months, ill_from, matured in (
            (5, "2026-03-05", 2),
            (5, "2026-03-06", 3),
            (6, "2026-03-01", 3),
            (6, "2026-01-01", 1),
            (23, "2026-01-02", 2),
            (24, "2026-01-01", 3),
        )
    ],
)
def test_the_tredicesima_of_a_sickness_stops_with_the_post(
    ccnl_id: str, months: int, ill_from: str, matured: int
) -> None:
    """Ill to 31 March; a month counts with 15 days (chiarimento a verbale 4).

    Below six months of seniority ten days accrue: from the 5th, four days
    worked and ten of sickness make 14, from the 6th they make 15.  From six
    months 45 days: from 1 January to 14 February, a day short of February;
    from the 2nd to the 15th.  From two years, 180.
    """
    day = date.fromisoformat(ill_from)
    result = _run(ccnl_id, 3, (months, day), SicknessEpisode("A", day, _LAST))

    assert _matured(result) == Decimal(matured)


def test_the_sickness_of_an_earlier_month_counts() -> None:
    """Eight days in February leave two of the ten: March has 9 + 2 days, not 15."""
    known = (4, date(2026, 2, 1))
    first = SicknessEpisode("A", date(2026, 2, 2), date(2026, 2, 9))
    second = SicknessEpisode("B", date(2026, 3, 10), _LAST)
    february = _run(_LIVE_IN, 2, known, first)
    march = _run(_LIVE_IN, 3, known, second, opening=february.closing_state)
    alone = _run(_LIVE_IN, 3, known, second)

    assert _matured(alone) - _matured(march) == Decimal(1)


@pytest.mark.parametrize(
    ("ccnl_id", "amount"),
    [(_LIVE_IN, "939.89"), (_REDUCED, "702.89"), (_HOURLY, "968.50")],
)
def test_four_months_of_sickness_cost_three_twelfths(ccnl_id: str, amount: str) -> None:
    """A year of service, ill from 1 March to 30 June: 45 days, to 14 April.

    April has 14 days, May and June none: nine twelfths of 1253.19, 937.19
    and 1291.33.
    """
    ill = SicknessEpisode("A", date(2026, 3, 1), date(2026, 6, 30))
    known, state = (12, date(2026, 1, 1)), None
    for month in range(1, 13):
        events = (ill,) if month in {3, 4, 5, 6} else ()
        result = _run(ccnl_id, month, known, *events, opening=state)
        state = result.closing_state
    paid = _run(ccnl_id, 12, known, opening=state, run=PayrollRun.thirteenth(2026, 12))

    assert paid.period_gross == Decimal(amount)
