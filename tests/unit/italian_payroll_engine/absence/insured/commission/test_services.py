"""The days away that hold no commissions, one condition at a time."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.commission import services
from italian_payroll_engine.absence.insured.commission.services import _holds
from italian_payroll_engine.absence.insured.injury.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.absence.insured.term.models import FixedTermInjury
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from italian_payroll_engine.sickness.services import (
    sickness_terms as run_sickness_terms,
)
from tests.unit.italian_payroll_engine.sickness.pay.test_episode_parts import (
    _terms as sickness_terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.census("commercio-confcommercio")
_DAY = date(2026, 3, 2)
_UNSOURCED = RuleProvenance(status=ProvenanceStatus.MISSING)
_LIMITED_INJURY = InjuryRules(
    integration_bands=(
        InjuryIntegrationBand(day_from=4, rate=Decimal(1)),
        InjuryIntegrationBand(day_from=30, rate=Decimal(0)),
    ),
    fixed_term=FixedTermInjury(from_day=1, annual_max_days=2),
    provenance=_UNSOURCED,
)
_STAFF_MATERNITY = InsuredAbsenceRules(
    maternity=MaternityRules(
        integration_rate=Decimal(1),
        integration_days=2,
        integration_categories=(WorkerCategory.IMPIEGATO,),
        provenance=_UNSOURCED,
    )
)


@pytest.mark.parametrize(
    ("kind", "rates", "own", "excluded", "base", "held"),
    [
        (SickDayKind.CARENZA, "0 1", None, False, None, True),
        (SickDayKind.CARENZA, "0 0", None, False, "70", False),
        (SickDayKind.INDEMNIFIED, "0.5 0.75", None, False, None, True),
        (SickDayKind.INDEMNIFIED, "0.5 0.5", None, False, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 0.5", None, False, "70", True),
        (SickDayKind.INDEMNIFIED, "0.5 0.75", "0.25", False, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 1", None, True, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 1", None, True, "70", True),
        (SickDayKind.BEYOND_COMPORTO, "0.5 0.5", None, False, None, False),
        (SickDayKind.BEYOND_COMPORTO, "0 0", None, False, "70", False),
        (SickDayKind.BEYOND_COMPORTO, "0.67 0.67", None, False, "70", True),
        (SickDayKind.FIXED_TERM_LIMIT, "0 0", None, False, "70", False),
    ],
)
def test_what_a_sick_day_holds(
    kind: SickDayKind,
    rates: str,
    own: str | None,
    excluded: bool,
    base: str | None,
    held: bool,
) -> None:
    """The employer pays a part of it, or INPS on a base."""
    inps, worker = (Decimal(rate) for rate in rates.split())
    segment = SickDaySegment(
        _DAY,
        _DAY,
        1,
        kind,
        inps,
        worker,
        ccnl_rate=None if own is None else Decimal(own),
    )
    stated = None if base is None else Decimal(base)

    assert _holds(segment, excluded=excluded, base=stated) is held


@pytest.mark.parametrize("employer_excluded", [True, False])
def test_sick_pay_retains_a_stated_base_even_when_employer_pay_is_excluded(
    *, employer_excluded: bool
) -> None:
    """The stated INPS daily base of EUR 70 holds commissions on the last day."""
    next_day, last = date(2026, 3, 3), date(2026, 3, 4)
    carenza = SickDaySegment(
        _DAY, next_day, 1, SickDayKind.CARENZA, Decimal(0), Decimal(1)
    )
    paid = SickDaySegment(
        last, last, 3, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal("0.5")
    )
    pay = EpisodePay((carenza, paid), (Decimal(2), Decimal(1)), inps_base=Decimal(70))
    assert tuple(services._unheld(pay, excluded=employer_excluded)) == (
        (_DAY, next_day) if employer_excluded else ()
    )


def test_episode_without_pay_is_carried_before_the_next_episode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The next episode sees the earlier one even though it posted nothing."""
    later = date(2026, 3, 6)
    first = SicknessEpisode("early", _DAY, _DAY)
    second = SicknessEpisode("late", later, later)
    original = replace(sickness_terms(excluded=True), apprentice=False)
    paid = SickDaySegment(later, later, 1, SickDayKind.CARENZA, Decimal(0), Decimal(1))
    pay = EpisodePay((paid,), (Decimal(1),))
    cure = Mock(side_effect=lambda terms, _episode: terms)
    monkeypatch.setattr(services, "cure_terms", cure)
    monkeypatch.setattr(
        services, "episode_span", Mock(side_effect=[(_DAY, _DAY), (later, later)])
    )
    monkeypatch.setattr(services, "episode_pay", Mock(side_effect=[None, pay]))
    assert tuple(services._sick_days((first, second), original)) == ()
    (held,) = cure.call_args_list[1].args[0].history.episodes
    assert (held.episode_id, held.ended_on, held.certified_until) == (
        "early",
        _DAY,
        _DAY,
    )


def _context(
    *events: WorkEvent,
    kind: RunKind = RunKind.REGULAR,
    average: int | None = 500,
    ccnl: str = "commercio-confcommercio",
    level: str = "4",
    prior: tuple[SicknessEpisode, ...] = (),
) -> RunContext:
    """Return the March context of an employee with a commission guarantee.

    Returns:
        The built context without running payroll.
    """
    hired = date(2020, 1, 1)
    opening = PeriodState.zero()
    run = PayrollRun(run_kind=kind, year=2026, month=3)
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id=ccnl,
        level_code=level,
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        category=WorkerCategory.IMPIEGATO,
        run=run,
        opening_state=replace(
            opening, accrual=replace(opening.accrual, sickness_episodes=prior)
        ),
        commission=None
        if average is None
        else CommissionFacts(
            fixed_part=Decimal(1000), twelve_month_average=Decimal(average)
        ),
        events=events,
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize("stated_base", [True, False])
def test_paternity_without_an_insurer_base_loses_commissions(
    *, stated_base: bool
) -> None:
    """Commercio art. 221: the insurer's base must include the commissions."""
    base = InpsSicknessBase(Decimal(2000), Decimal(0)) if stated_base else None
    ctx = _context(PaternityLeaveEvent((_DAY,), paternity_base_pay=base))
    assert services.days_without_commissions(ctx) == (
        frozenset() if stated_base else {_DAY}
    )


@pytest.mark.parametrize("stated_base", [True, False])
@pytest.mark.parametrize("end", [14, 15, 16])
def test_the_five_maternity_months_end_on_march_fifteenth(
    end: int, *, stated_base: bool
) -> None:
    """From October 16 the CCNL top-up includes March 15, but not March 16."""
    base = InpsSicknessBase(Decimal(2000), Decimal(0)) if stated_base else None
    event = MaternityLeaveEvent(
        date(2026, 3, 14),
        date(2026, 3, end),
        first_day_of_leave=date(2025, 10, 16),
        maternity_base_pay=base,
    )
    ctx = _context(event)
    assert services.days_without_commissions(ctx) == (
        {date(2026, 3, 16)} if not stated_base and end == 16 else frozenset()
    )


@pytest.mark.parametrize(
    ("rules", "category", "days"),
    [
        pytest.param(_STAFF_MATERNITY, WorkerCategory.IMPIEGATO, (), id="staff"),
        pytest.param(_STAFF_MATERNITY, WorkerCategory.OPERAIO, (_DAY,), id="not-staff"),
        pytest.param(_STAFF_MATERNITY, None, (_DAY,), id="category-unknown"),
        pytest.param(None, WorkerCategory.IMPIEGATO, (_DAY,), id="no-clause"),
    ],
)
def test_only_the_categories_covered_by_the_maternity_clause_keep_commissions(
    rules: InsuredAbsenceRules | None,
    category: WorkerCategory | None,
    days: tuple[date, ...],
) -> None:
    """The second day of leave is topped up for staff only; no base is stated."""
    event = MaternityLeaveEvent(_DAY, _DAY, first_day_of_leave=date(2026, 3, 1))
    terms = replace(insured_terms(_context(event)), rules=rules, category=category)

    assert tuple(services._maternity_days(event, terms)) == days


@pytest.mark.parametrize(
    ("long_absence", "days"), [(True, (_DAY,)), (False, ()), (None, ())]
)
def test_a_long_absence_after_the_birth_loses_the_commissions_of_the_top_up(
    *, long_absence: bool | None, days: tuple[date, ...]
) -> None:
    """A top-up due only within a limit of months does not hold them past it."""
    event = MaternityLeaveEvent(_DAY, _DAY, long_absence_after_birth=long_absence)
    rules = InsuredAbsenceRules(
        maternity=MaternityRules(
            integration_rate=Decimal(1),
            integration_months=5,
            longest_absence_after_birth=7,
            provenance=_UNSOURCED,
        )
    )
    terms = replace(insured_terms(_context(event)), rules=rules)

    assert tuple(services._maternity_days(event, terms)) == days


@pytest.mark.parametrize("end", [15, 16, 17])
def test_injury_without_the_top_up_loses_commissions_from_day_180(end: int) -> None:
    """Commercio art. 193: September 17 plus 180 days is March 16."""
    event = WorkInjuryEvent(date(2025, 9, 17), date(2026, 3, end))
    assert services.days_without_commissions(_context(event)) == {
        date(2026, 3, day) for day in range(16, end + 1)
    }


@pytest.mark.parametrize(
    ("rules", "used", "unheld"),
    [
        pytest.param(None, None, (6, 7, 8), id="no-insured-rules"),
        pytest.param(
            InjuryRules(provenance=_UNSOURCED), None, (6, 7, 8), id="no-top-up"
        ),
        pytest.param(
            InjuryRules(integration_rate=Decimal(1), provenance=_UNSOURCED),
            None,
            (),
            id="flat-top-up",
        ),
        pytest.param(_LIMITED_INJURY, None, (8,), id="unstated-previous-days"),
        pytest.param(_LIMITED_INJURY, 1, (7, 8), id="one-day-already-used"),
    ],
)
def test_injury_days_without_a_top_up_start_after_the_waiting_days(
    rules: InjuryRules | None, used: int | None, unheld: tuple[int, ...]
) -> None:
    """March 2 plus three waiting days: INAIL starts March 6.

    The two-day annual cap covers March 6 and 7 when unused, or March 6
    alone when an earlier injury already used one day.
    """
    event = WorkInjuryEvent(_DAY, date(2026, 3, 8), top_up_days_in_year=used)
    terms = replace(
        insured_terms(_context(event)),
        rules=None if rules is None else InsuredAbsenceRules(injury=rules),
        permanent=False,
    )

    assert tuple(services._injury_days(event, terms)) == tuple(
        date(2026, 3, day) for day in unheld
    )


@pytest.mark.parametrize("apprentice", [False, True])
def test_a_waiting_day_loses_commissions_for_an_excluded_apprentice(
    *, apprentice: bool
) -> None:
    """The employer's carenza pay includes commissions unless it is excluded."""
    episode = SicknessEpisode("waiting", _DAY, _DAY, short_absence_exempt=False)
    terms = run_sickness_terms(_context(episode))
    rules = terms.rules
    assert rules is not None
    terms = replace(
        terms,
        apprentice=apprentice,
        rules=replace(
            rules,
            ccnl=rules.ccnl.model_copy(update={"apprentices_excluded": True}),
            worker=replace(rules.worker, apprentice=apprentice),
        ),
    )

    assert tuple(services._sick_days((episode,), terms)) == (
        (_DAY,) if apprentice else ()
    )


def test_the_fifth_short_sickness_loses_commissions_on_waiting_days() -> None:
    """Commercio art. 186: history makes the fifth waiting period unpaid."""
    earlier = tuple(
        SicknessEpisode(f"prior-{day}", day, day, short_absence_exempt=False)
        for day in (
            date(2026, 1, 8),
            date(2026, 1, 20),
            date(2026, 2, 3),
            date(2026, 2, 17),
        )
    )
    end = _DAY + timedelta(days=2)
    current = SicknessEpisode("current", _DAY, end, short_absence_exempt=False)
    assert (
        services.days_without_commissions(_context(current, prior=earlier[:3]))
        == frozenset()
    )
    assert services.days_without_commissions(_context(current, prior=earlier)) == {
        _DAY,
        _DAY + timedelta(days=1),
        end,
    }


@pytest.mark.parametrize(
    ("kind", "average", "ccnl", "level", "has_work_rules"),
    [
        (RunKind.THIRTEENTH, 500, "commercio-confcommercio", "4", True),
        (RunKind.REGULAR, 0, "commercio-confcommercio", "4", True),
        (RunKind.REGULAR, None, "metalmeccanico-federmeccanica", "C3", True),
        pytest.param(
            RunKind.REGULAR,
            500,
            "commercio-confcommercio",
            "4",
            False,
            id="no-work-rules",
        ),
    ],
)
def test_only_the_regular_commission_guarantee_counts_absences(
    kind: RunKind,
    average: int | None,
    ccnl: str,
    level: str,
    *,
    has_work_rules: bool,
) -> None:
    """No exclusions without average commissions and a regular monthly guarantee."""
    ctx = _context(
        PaternityLeaveEvent((_DAY,)), kind=kind, average=average, ccnl=ccnl, level=level
    )
    if not has_work_rules:
        bare = ctx.contract.ccnl.model_copy(update={"work_rules": None})
        ctx = replace(ctx, contract=replace(ctx.contract, ccnl=bare))
    assert services.days_without_commissions(ctx) == frozenset()
