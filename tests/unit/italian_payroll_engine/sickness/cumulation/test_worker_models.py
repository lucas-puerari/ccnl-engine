"""Employment facts and dated boundaries used by cumulative sickness."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.inputs import (
    Apprentice,
    Employment,
    FixedTerm,
    Permanent,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.sickness.cumulation.worker import models
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRE = date(2026, 1, 1)
_TRIAL = date(2026, 2, 1)
_KNOWN = date(2026, 3, 1)
_TERM = date(2026, 6, 30)
_END = date(2026, 7, 1)
_ROLES = frozenset({"certified_disability"})


@pytest.mark.parametrize(
    ("contract", "programme", "elapsed", "months", "term"),
    [
        (Apprentice(months_elapsed=4, programme_months=24), 24, 4, 24, None),
        (FixedTerm(planned_months=6, term_ends_on=_TERM), None, None, 6, _TERM),
    ],
)
def test_worker_facts_preserve_stated_employment_and_schedule(
    contract: Apprentice | FixedTerm,
    programme: int | None,
    elapsed: int | None,
    months: int,
    term: date | None,
) -> None:
    """A 20-hour week out of 40 is half-time; term and training dates stay distinct."""
    seniority = new_hire()
    pattern = WorkPattern(months=frozenset({1, 2, 3}))
    employment = Employment(
        "fixture",
        "sample",
        contract,
        employment_period=EmploymentPeriod(
            started_on=_HIRE, ended_on=_END, probation_until=_TRIAL
        ),
        seniority=seniority,
        roles=_ROLES,
        full_time_week_days=5,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=pattern,
    )
    holidays = bundled_repository().load_national_holidays()
    assert models.worker_facts(employment, holidays, _KNOWN) == SicknessWorker(
        seniority=seniority,
        hired_on=_HIRE,
        known_from=_KNOWN,
        fixed_term=term is not None,
        probation_until=_TRIAL,
        apprentice=programme is not None,
        programme_months=programme,
        training_months_elapsed=elapsed,
        week_days=5,
        holidays=holidays,
        disabled=True,
        contract_months=months,
        work_pattern=pattern,
        weekly_hours=Decimal(20),
        hours_share=Decimal(".5"),
        term_ends_on=term,
        employment_ends_on=_END,
    )


def _opening(accrual: EmploymentAccrualState, *, known: bool = True) -> PeriodState:
    return replace(PeriodState.zero(), accrual=accrual, history_known=known)


@pytest.mark.parametrize(
    ("opening", "carried"),
    [
        pytest.param(PeriodState.zero(), False, id="zero"),
        pytest.param(
            _opening(
                EmploymentAccrualState(
                    competence_runs=(PayrollRunId(2025, 12, RunKind.REGULAR),)
                )
            ),
            True,
            id="runs",
        ),
        pytest.param(
            _opening(
                EmploymentAccrualState(
                    competence_runs=(PayrollRunId(2026, 1, RunKind.REGULAR),)
                ),
                known=False,
            ),
            False,
            id="opened-from-zero",
        ),
        pytest.param(
            _opening(
                EmploymentAccrualState(
                    sickness_episodes=(SicknessEpisode("old", _HIRE, _HIRE),)
                ),
                known=False,
            ),
            True,
            id="an-illness",
        ),
    ],
)
def test_what_the_opening_state_says_of_the_illnesses_before(
    opening: PeriodState, *, carried: bool
) -> None:
    """Runs of before or an illness; not a chain that began from zero."""
    assert models._history_carried(opening) is carried


@pytest.mark.parametrize("with_work", [True, False])
def test_worker_of_forwards_probation_and_joins_injury_spans(
    with_work: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Earlier and current injuries reach cumulation, but sickness does not."""
    ccnl = load_ccnl("bancari-abi")
    clause = present(present(ccnl.work_rules).probation_exit)
    if not with_work:
        ccnl = ccnl.model_copy(update={"work_rules": None})
    injury_start, injury_end = date(2026, 3, 9), date(2026, 3, 10)
    previous = (date(2026, 2, 3), date(2026, 2, 4))
    employment = Employment(
        "bancari-abi",
        "sample",
        Permanent(),
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(started_on=_HIRE),
        roles=_ROLES,
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                **vars(employment),
                events=(
                    WorkInjuryEvent(injury_start, injury_end),
                    SicknessEpisode("sick", _TRIAL, _TRIAL),
                ),
            ),
            repo=bundled_repository(),
            opening=_opening(
                EmploymentAccrualState(
                    sickness_known_from=_KNOWN, injury_spans=(previous,)
                )
            ),
            contract=SimpleNamespace(ccnl=ccnl, level=SimpleNamespace(code="resolved")),
        ),
    )
    probation = Mock(return_value=_TRIAL)
    monkeypatch.setattr(models, "first_day_after_maximum", probation)
    facts = models.worker_of(ctx)
    assert (facts.probation_limit_on, facts.known_from, facts.hours_share) == (
        _TRIAL if with_work else None,
        _KNOWN,
        Decimal(1),
    )
    assert not facts.history_carried
    assert facts.holidays == ctx.repo.load_national_holidays()
    assert facts.injury_spans == (previous, (injury_start, injury_end))
    if with_work:
        probation.assert_called_once_with(
            clause, _HIRE, "resolved", WorkerCategory.IMPIEGATO, _ROLES
        )
    else:
        probation.assert_not_called()


def test_contract_days_includes_a_same_day_expiry() -> None:
    """1 January through 1 January is one day, not two."""
    assert SicknessWorker(hired_on=_HIRE, term_ends_on=_HIRE).contract_days() == 1
