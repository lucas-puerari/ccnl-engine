"""Turismo, where the open-air businesses have the clauses of the hotels.

Titolo XI of the 2010 text repeats Titolo X (scan pp. 199-206): art. 260
the seasonal supplement of art. 209, art. 261 the fifteen days of notice of
art. 210, art. 262 c. 1 the pay to the term of art. 211, arts. 272 c. 4 and
277 the twenty-sixths of arts. 221 and 225, art. 278 the sickness of art.
228, arts. 282-287 the CO.VE.L.CO. contribution of arts. 244-249.  A run
of a campsite pays each of them as the run of a hotel, whose amounts have
their own tests.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

_END = date(2026, 3, 10)
_SEASONAL = {"options": {"seasonal_business": "seasonal"}}


def _dismissed(hired: date) -> EmploymentPeriod:
    return EmploymentPeriod(hired, _END, TerminationCause.DISMISSAL, just_cause=False)


def _season() -> FixedTerm:
    """Return a seasonal contract to 30 April 2026.

    Returns:
        The contract, its term stated.
    """
    return FixedTerm(
        renewals=0,
        naspi_exclusion=NaspiExclusion.SEASONAL,
        term_ends_on=date(2026, 4, 30),
    )


_CASES: dict[str, tuple[str, dict[str, Any]]] = {
    "seasonal-supplement": (
        "maggiorazione_stagionale",
        {
            "employment": {"contract_type": _season()},
            "employer": {**_SEASONAL, "seasonal_rate": Decimal("0.08")},
        },
    ),
    "seasonal-notice": (
        "_evt0",
        {
            "period": _dismissed(date(2025, 1, 1)),
            "events": (NoticeIndemnityEvent(_END),),
            "employer": _SEASONAL,
        },
    ),
    "fixed-term-end": (
        "_evt0",
        {
            "period": _dismissed(date(2026, 1, 1)),
            "events": (NoticeIndemnityEvent(_END),),
            "employment": {"contract_type": _season()},
        },
    ),
    "partial-month": (
        "leave_ferie",
        {"period": _dismissed(date(2026, 1, 10))},
    ),
    "sickness": (
        "_intg",
        {
            "events": (SicknessEpisode("s", date(2026, 3, 2), date(2026, 3, 15)),),
            "employment": {"category": WorkerCategory.OPERAIO},
        },
    ),
    "covelco": (
        "covelco",
        {"employer": {"contractual_funds": frozenset({"covelco"})}},
    ),
}


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
@pytest.mark.parametrize("case", _CASES)
def test_a_campsite_pays_as_a_hotel(ccnl: str, case: str) -> None:
    """Every pay item is the same, the one of the clause among them."""
    item, facts = _CASES[case]
    employer = {**facts.get("employer", {}), "subsector": "aria_aperta"}
    hotel = run("regular", 3, ccnl=ccnl, **facts)
    campsite = run("regular", 3, ccnl=ccnl, **{**facts, "employer": employer})

    paid = {i.item_id: i.amount for i in hotel.pay_items}
    assert any(item in item_id.lower() for item_id in paid)
    assert {i.item_id: i.amount for i in campsite.pay_items} == paid
