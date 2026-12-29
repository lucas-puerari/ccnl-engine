"""Multiservizi art. 69 (2021 text, p. 80): the shares of the ASIM fund.

"per ogni lavoratore dipendente in forza con rapporto di lavoro a tempo
indeterminato [...] ivi compresi i lavoratori con contratto di apprendistato":
4.00 a month of the employer up to 28 hours a week, 6.00 above them.  "Per le
iscrizioni successive a settembre 2012 la quota una tantum a titolo di
iscrizione da versare è pari a 0,50 per ciascun lavoratore nuovo iscritto", part
time and full time alike, none for one the fund has already.  The employer owes
the 10% of L. 166/1991 art. 9-bis on both; the worker pays nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.inputs import Apprentice, FixedTerm, Permanent, WeeklyHours
from italian_payroll_engine.results import AccountKind
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    HIRED,
    OPERAIO,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_ASIM = frozenset({"asim"})
_UNKNOWN = "fund_first_enrolment_unknown"


def _shares(result: PeriodResult) -> tuple[Decimal, Decimal]:
    """Return the share of the employer and its solidarity contribution.

    Returns:
        The sums posted for the fund.
    """
    entries = [e for e in result.ledger_entries if "asim" in e.entry_id]
    assert all(e.account is not AccountKind.BILATERAL_FUND_EMPLOYEE for e in entries)
    share = sum(
        (
            e.amount
            for e in entries
            if e.account is AccountKind.BILATERAL_FUND_EMPLOYER
            and not e.entry_id.endswith("_solidarity")
        ),
        Decimal(0),
    )
    levy = sum(
        (e.amount for e in entries if e.entry_id.endswith("_solidarity")), Decimal(0)
    )
    return share, levy


def _run(
    ccnl: str,
    number: int = 1,
    contract: Apprentice | FixedTerm | None = None,
    joined: frozenset[str] | None = frozenset(),
    hours: int | None = None,
) -> PeriodResult:
    part_time: dict[str, Any] = (
        {}
        if hours is None
        else {
            "weekly_hours": WeeklyHours(Decimal(hours)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
        }
    )
    return run(
        "regular",
        number,
        ccnl=ccnl,
        hired=HIRED,
        employment={
            "level_code": "2",
            "category": OPERAIO,
            "roles": frozenset(),
            "contract_type": contract or Permanent(),
            "funds_joined_before": joined,
            **part_time,
        },
        employer={"contractual_funds": _ASIM},
    )


@pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])
@pytest.mark.parametrize(
    ("hours", "january", "february"),
    [
        (None, ("6.50", "0.65"), ("6.00", "0.60")),
        (29, ("6.50", "0.65"), ("6.00", "0.60")),
        (28, ("4.50", "0.45"), ("4.00", "0.40")),
    ],
    ids=["full-time", "29-hours", "28-hours"],
)
def test_the_share_and_the_fee_of_a_new_member(
    ccnl: str,
    hours: int | None,
    january: tuple[str, str],
    february: tuple[str, str],
) -> None:
    """Hired in January: 0.50 more that month, whatever the hours."""
    assert _shares(_run(ccnl, hours=hours)) == tuple(map(Decimal, january))
    assert _shares(_run(ccnl, 2, hours=hours)) == tuple(map(Decimal, february))


def test_a_member_of_the_fund_owes_no_new_fee() -> None:
    """Taken over from another firm; not stated, the fee is charged with a notice."""
    before, unstated = _run(ANIP, joined=_ASIM), _run(ANIP, joined=None)

    assert _shares(before) == (Decimal("6.00"), Decimal("0.60"))
    assert _shares(unstated) == (Decimal("6.50"), Decimal("0.65"))
    assert _UNKNOWN in {i.code for i in unstated.issues}


def test_an_apprentice_is_a_member_and_a_fixed_term_is_not() -> None:
    """The apprentice pays nothing more and the firm 6.50, for a term nothing."""
    apprentice = Apprentice(months_elapsed=0, hired_on_unemployment_benefit=False)
    term = FixedTerm(term_ends_on=date(2026, 9, 30))

    assert _shares(_run(ANIP, contract=apprentice)) == (
        Decimal("6.50"),
        Decimal("0.65"),
    )
    assert _shares(_run(ANIP, contract=term)) == (Decimal(0), Decimal(0))
