"""The run pays the days of leave at the hours of the months they matured in.

Logistica art. 56 c. 22 (testo unico of 25 September 2025, p. 71).  Staff of
level 3 in November 2026: 1,946.84 a month at full time, 88.492727 a day (over
22); at 20 hours of 40, 973.42.  The balances of the opening state are stated
in days that matured at full time, unless the test says otherwise.  Drivers of
level B3 in December: 2,010.37, 91.380455 a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.handlers import LeaveTerms
from italian_payroll_engine.leave.services import leave_terms
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext
_STAFF = "logistica-trasporto-confetra"
_FULL = WeeklyHours(Decimal(40))
_HALF = WeeklyHours(Decimal(20))


def _terms(ccnl: CCNL, level: str, roles: frozenset[str]) -> LeaveTerms:
    request = SimpleNamespace(
        roles=roles, level_code=level, weekly_hours=_HALF, full_time_weekly_hours=_FULL
    )
    contract = SimpleNamespace(
        ccnl=ccnl, tctx=SimpleNamespace(competence=date(2026, 11, 1))
    )
    return leave_terms(
        cast("RunContext", SimpleNamespace(contract=contract, request=request))
    )


def test_the_terms_of_a_ccnl_without_rules_or_ruleset() -> None:
    """No leave rules; the ruleset is the CCNL and the year of the run."""
    ccnl = load_ccnl(_STAFF).model_copy(update={"work_rules": None, "ruleset": None})

    assert _terms(ccnl, "3", frozenset()) == LeaveTerms(
        None, f"ccnl/{_STAFF}", "2026", Decimal("0.5"), frozenset()
    )


@pytest.mark.parametrize(
    ("ccnl_id", "role", "paid"),
    [
        ("studi-professionali-confprofessioni", "lavoro_intermittente", True),
        ("studi-professionali-confprofessioni", "other", False),
        (_STAFF, "lavoro_intermittente", False),
    ],
)
def test_the_leave_of_an_intermittent_worker_is_in_the_hours(
    ccnl_id: str, role: str, *, paid: bool
) -> None:
    """Only with the role, and in a CCNL that pays the hours with the leave."""
    terms = _terms(load_ccnl(ccnl_id), "3", frozenset({role}))

    assert terms.with_hours is paid


@pytest.mark.parametrize(
    ("level", "apart"),
    [("5", frozenset()), ("1", frozenset({LeaveBucket.GIORNATE_PERMESSO}))],
)
def test_the_day_permits_of_a_worker_paid_by_the_percentage(
    level: str, apart: frozenset[LeaveBucket]
) -> None:
    """Pubblici esercizi: an extra of level 5 has the all-inclusive rate instead.

    The table of the extra names the levels from 4 to 7: at level 1 the
    percentage pays, and the day permits are paid apart.
    """
    fipe = load_ccnl("pubblici-esercizi-fipe-angem")
    terms = _terms(fipe, level, frozenset({"percentualista", "extra"}))

    assert terms.by_event == apart
