"""Who takes which share of an una tantum, at which level and in which run.

A part time takes the hours of the run over the full time, or the flat share
its clause sets (:class:`~.models.PartTimeShares`); a clause that takes off
the months lost of the covered period counts the part time in them, unless
it sets that share.  An apprentice takes the share of the clause
(``apprentice_share``) or the amount of the level the apprenticeship pays
(``apprentice_pay_level``).  A clause with a table for each sub-sector
pays that of the employer, and none while it is not stated.

The run that pays its month pays the installment of that month: the regular
run, or a termination run when the regular one is not closed.  A clause
that keeps the una tantum of a worker who leaves (``paid_on_exit``) has the
last month of the employment pay the installments still to come, and the
later months none; one that keeps it for some ends only (``exit_causes``) pays
them when the end is one of those, and that of the month otherwise.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.rules import apprentice_pay_level
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm
from italian_payroll_engine.run.models import PayrollRun, RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.una_tantum.models import (
        PartTimeShares,
        UnaTantum,
        UnaTantumInstallment,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "due_installments",
    "exit_cause_missing",
    "installment_level",
    "level_amount",
    "subsector_unknown",
    "worker_share",
]

_ONE = Decimal(1)
_ZERO = Decimal(0)
_WEEKS_A_YEAR = 52
_MONTHS_A_YEAR = 12
#: The programmes paid on the hours of training, not by a level.
_DUAL = frozenset({
    ApprenticeshipProgramme.FIRST_LEVEL,
    ApprenticeshipProgramme.THIRD_LEVEL,
})


def _flat_share(shares: PartTimeShares, weekly: Decimal) -> Decimal:
    """Return the share the clause sets for a part time of ``weekly`` hours.

    Returns:
        The higher share when the hours of a month, 52 weeks over 12, exceed
        the threshold.
    """
    monthly = weekly * _WEEKS_A_YEAR / _MONTHS_A_YEAR
    return shares.above_share if monthly > shares.above_monthly_hours else shares.share


def _part_time_share(request: PeriodCalculationRequest, una: UnaTantum) -> Decimal:
    """Return the share the part time of the run leaves.

    Returns:
        1 when not part time, or when the months lost carry the part time.
    """
    weekly, full = request.weekly_hours, request.full_time_weekly_hours
    if weekly is None or full is None or weekly.value >= full.value:
        return _ONE
    if una.part_time_shares is not None:
        return _flat_share(una.part_time_shares, weekly.value)
    return _ONE if una.period_reductions else weekly.value / full.value


def worker_share(request: PeriodCalculationRequest, una: UnaTantum) -> Decimal:
    """Return the share of the amounts of ``una`` the worker is owed.

    Returns:
        The share of the part time, times that of an apprentice.
    """
    share = _part_time_share(request, una)
    if una.apprentice_share is None or not isinstance(
        request.contract_type, Apprentice
    ):
        return share
    return share * una.apprentice_share


def installment_level(
    request: PeriodCalculationRequest, ccnl: CCNL, una: UnaTantum
) -> str:
    """Return the level whose amount of ``una`` the worker is owed.

    Returns:
        The level the apprenticeship pays when ``una`` pays the apprentices
        by their economic treatment, the level of the request otherwise.
    """
    if not una.apprentice_pay_level:
        return request.level_code
    employment = request.contract_type
    if isinstance(employment, Apprentice) and employment.programme not in _DUAL:
        return apprentice_pay_level(
            ccnl, request.level_code, employment, request.category
        )
    return request.level_code


def subsector_unknown(
    request: PeriodCalculationRequest, installment: UnaTantumInstallment
) -> bool:
    """Return whether the table of ``installment`` depends on an unstated fact.

    Returns:
        ``True`` when each sub-sector has its table and the employer states
        none.
    """
    return bool(installment.subsector_amounts) and request.employer.subsector is None


def level_amount(
    request: PeriodCalculationRequest, installment: UnaTantumInstallment, level: str
) -> Decimal | None:
    """Return the amount of ``installment`` for ``level``.

    Returns:
        That of the table of the employer's sub-sector when each has its own;
        zero when the sub-sector is not stated and some table pays the level;
        ``None`` for a level the table does not pay.
    """
    tables = installment.subsector_amounts
    if not tables:
        return installment.amounts.get(level)
    if subsector_unknown(request, installment):
        return _ZERO if any(level in table for table in tables.values()) else None
    return tables.get(request.employer.subsector or "", {}).get(level)


def _pays_month(request: PeriodCalculationRequest, kind: RunKind) -> bool:
    """Return whether the run pays its month.

    Returns:
        ``True`` for the regular run, and for a termination run when the
        regular run of the month is not closed.
    """
    if kind is not RunKind.TERMINATION:
        return kind is RunKind.REGULAR
    month = request.period_id
    regular = PayrollRun.regular(month.year, month.month).identifier
    return regular not in request.opening_state.accrual.competence_runs


def _requested(installment: UnaTantumInstallment, roles: frozenset[str] | None) -> bool:
    """Return whether the caller asks for a monthless installment.

    Returns:
        ``True`` only for a stated eligible past-service role.
    """
    return installment.paid_in is None and installment.required_role in (roles or ())


def _exit_installments(
    una: UnaTantum, request: PeriodCalculationRequest, run: date, ended: date
) -> tuple[UnaTantumInstallment, ...]:
    """Select installments due at exit, including a requested monthless one.

    Returns:
        Only those due in this run and unpaid future dated installments
        retained on the worker's type of exit.
    """
    period = request.employment_period
    left = una.installments if run == ended.replace(day=1) else ()
    kept = not una.exit_causes or (
        period is not None and period.ended_by in una.exit_causes
    )
    return tuple(
        i
        for i in left
        if i.paid_in == run
        or (kept and i.paid_in is not None and i.paid_in > run)
        or _requested(i, getattr(request, "roles", None))
    )


def due_installments(
    request: PeriodCalculationRequest, una: UnaTantum, kind: RunKind
) -> tuple[UnaTantumInstallment, ...]:
    """Return the installments of ``una`` the run pays.

    Returns:
        That of the month of the run; from the last month of an employment
        whose exit pays ``una``, all those left in that month and none later.
        A regular run of the last month closed before the exit was known
        leaves them unpaid: compute it again with the end date.
    """
    if not _pays_month(request, kind):
        return ()
    run = date(request.period_id.year, request.period_id.month, 1)
    period = request.employment_period
    ended = None if period is None else period.ended_on
    if una.paid_on_exit and ended is not None and run >= ended.replace(day=1):
        return _exit_installments(una, request, run, ended)
    return tuple(
        i
        for i in una.installments
        if i.paid_in == run or _requested(i, getattr(request, "roles", None))
    )


def exit_cause_missing(
    request: PeriodCalculationRequest, una: UnaTantum, kind: RunKind
) -> bool:
    """Return whether installments of ``una`` wait for the cause of the exit.

    Returns:
        ``True`` in the run that pays the last month of an employment whose
        end is not stated, when ``una`` pays the installments still to come
        for some ends only.  A fixed term with no cause stated ends at its
        term, which none of the causes is.
    """
    period = request.employment_period
    if not una.exit_causes or period is None or period.ended_on is None:
        return False
    if isinstance(request.contract_type, FixedTerm):
        return False
    run = date(request.period_id.year, request.period_id.month, 1)
    return (
        period.ended_by is None
        and run == period.ended_on.replace(day=1)
        and _pays_month(request, kind)
        and any(i.paid_in is not None and i.paid_in > run for i in una.installments)
    )
