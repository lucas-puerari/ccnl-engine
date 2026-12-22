"""A run that ends an employment, and the notice the engine reads for it."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, NamedTuple

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.period.inputs import DismissalGround, TerminationCause
from ccnl_engine.events import NoticeIndemnityEvent
from ccnl_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.decision.models import CalculationDecision
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.employment.inputs import Contract
    from ccnl_engine.period.results import PeriodResult
    from ccnl_engine.sickness.models import SicknessEpisode

__all__ = ["Leaver", "apprentice_until", "decision", "length", "terminate", "tfr_quota"]


class Leaver(NamedTuple):
    """The worker who leaves: CCNL, level, category and first day."""

    ccnl_id: str
    level: str
    hired_on: date
    category: WorkerCategory | None = None
    contract: Contract | None = None


def apprentice_until(training_end: date) -> Apprentice:
    """Return an apprentice whose training ends on ``training_end``.

    Returns:
        The apprentice, not hired from an unemployment benefit.
    """
    return Apprentice(
        months_elapsed=35,
        training_ends_on=training_end,
        hired_on_unemployment_benefit=False,
    )


def terminate(
    worker: Leaver,
    act: date,
    cause: TerminationCause = TerminationCause.DISMISSAL,
    *,
    ended: date | None = None,
    just_cause: bool = False,
    ground: DismissalGround | None = None,
    probation_until: date | None = None,
    sickness: tuple[SicknessEpisode, ...] = (),
) -> PeriodResult:
    """Return the run of the month the employment ends in, without a notice given.

    Returns:
        The result of the run; the employment ends on ``ended``, by default
        the day of the act, on a full-time week of five days.
    """
    last = ended or act
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(last.year, last.month),
            payment_date=date(last.year, last.month, 28),
            employment=Employment(
                ccnl_id=worker.ccnl_id,
                level_code=worker.level,
                category=worker.category,
                contract_type=worker.contract or Permanent(),
                employment_period=EmploymentPeriod(
                    worker.hired_on,
                    last,
                    cause,
                    None if cause is TerminationCause.DEATH else just_cause,
                    dismissal_ground=ground,
                    probation_until=probation_until,
                ),
                full_time_week_days=5,
                seniority=SeniorityFact.since(
                    worker.hired_on, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(
                    NoticeIndemnityEvent(act, withheld_from_worker=True),
                    *sickness,
                )
            ),
        )
    )


def decision(result: PeriodResult, reason: str) -> CalculationDecision:
    """Return the one notice decision of ``result`` with ``reason``.

    Returns:
        The decision; a run without it, or with two, fails the test.
    """
    (found,) = [
        d
        for d in result.decisions
        if d.capability == "termination_notice" and d.reason_code == reason
    ]
    return found


def tfr_quota(result: PeriodResult) -> Decimal:
    """Return the TFR quota of the run.

    Returns:
        The amount of its one TFR item, net of the 0.50% of L. 297/1982.
    """
    (quota,) = [i for i in result.pay_items if i.item_id.startswith("tfr_2026")]
    return quota.amount


def length(
    ccnl_id: str,
    level: str,
    months: int,
    category: WorkerCategory | None = None,
    cause: TerminationCause = TerminationCause.DISMISSAL,
    *,
    part_month: bool = False,
    received_on: date = date(2026, 3, 10),
) -> tuple[int, int] | None:
    """Return the months and days of notice of a level after ``months`` of service.

    Returns:
        The months and the days of the band, ``None`` without one.
    """
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(
        level,
        cause,
        months,
        category,
        part_month=part_month,
        received_on=received_on,
    )
    return None if band is None else (band.months, band.days)
