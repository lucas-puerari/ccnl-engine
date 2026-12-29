"""Payroll runs of 2026 for the Chimica-farmaceutica text cases.

Full time, permanent, hired on 1 January 2025 by an employer of fifty that
pays a premio di partecipazione, so without the elemento perequativo.  The
monthly pay (TEM) from 1 July 2026, renewal of 15 April 2025 (PDF p. 48) and
the Federchimica tables of the other sectors:

- D1: 2,420.26; Fibre 2,356.26; Abrasivi 2,166.50.
- A1: 3,338.48 and the EAR of the quadri, 190.00.
- Lubrificanti e GPL, level D: 2,485.00; Q1: 3,652.00; F: 2,123.00.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

from italian_payroll_engine import Headcount
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

CCNL = "chimica-farmaceutica-federchimica"
HIRED = date(2025, 1, 1)


def month(
    number: int,
    level: str = "D1",
    sector: str | None = None,
    *,
    kind: str = "regular",
    events: tuple[WorkEvent, ...] = (),
    hired: date = HIRED,
    ended: date | None = None,
    employment: dict[str, Any] | None = None,
    employer: dict[str, Any] | None = None,
    facts: dict[str, Any] | None = None,
) -> PeriodResult:
    """Return the run of a month of 2026 for a worker of ``sector``.

    Returns:
        The payroll result.
    """
    return run(
        kind,
        number,
        ccnl=CCNL,
        hired=hired,
        ended=ended,
        events=events,
        facts=facts,
        employment={"level_code": level, **(employment or {})},
        employer={
            "headcount": Headcount(50),
            "subsector": sector,
            "second_level_premium": True,
            **(employer or {}),
        },
    )
