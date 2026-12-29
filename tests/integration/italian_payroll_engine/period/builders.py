"""Period requests for one worker of a 50-employee employer in 2026.

Integration tests that run one period of a bundled CCNL build the request
here: Metalmeccanico C3 by default, an impiegato (the level fixes no
category, the industria INPS employer rate depends on it), paid on the
28th of the month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import (
    WeeklyHours,
)
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
    from italian_payroll_engine.ledger.models import AccountKind
    from italian_payroll_engine.period.results import PeriodResult

__all__ = ["METALMECCANICO", "YEAR", "account_total", "period_request"]

METALMECCANICO = "metalmeccanico-federmeccanica"
YEAR = 2026


def period_request(
    month: int = 1,
    opening: PeriodState | None = None,
    events: tuple[object, ...] = (),
    ccnl: str = METALMECCANICO,
    level: str = "C3",
    weekly_hours: int | None = None,
    contributable_hours: Decimal | None = None,
    contract_type: object | None = None,
    contribution_history: ContributionHistory | None = None,
) -> PeriodCalculationRequest:
    """Return the request of one regular period of ``month`` 2026.

    Returns:
        The request, with a zero opening state unless ``opening`` is given.
    """
    if opening is None:
        opening = PeriodState.zero()
    ct = contract_type if contract_type is not None else Permanent()
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=YEAR, month=month),
        payment_date=date(YEAR, month, 28),
        ccnl_id=ccnl,
        level_code=level,
        opening_state=opening,
        events=events,  # type: ignore[arg-type]
        weekly_hours=None
        if weekly_hours is None
        else WeeklyHours(Decimal(weekly_hours)),
        contributable_hours=(
            None
            if contributable_hours is None
            else ContributableHours(contributable_hours)
        ),
        contract_type=ct,  # type: ignore[arg-type]
        contribution_history=contribution_history,
        category=WorkerCategory.IMPIEGATO if ccnl == METALMECCANICO else None,
    )


def account_total(result: PeriodResult, account: AccountKind) -> Decimal:
    """Return the sum of the ledger entries of ``result`` on ``account``.

    Returns:
        The total, zero when no entry is on the account.
    """
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),
        Decimal(0),
    )
