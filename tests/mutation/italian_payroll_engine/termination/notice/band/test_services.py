"""The choice of the dismissal band, and the facts asked before it.

The rules are small ones on a Poste base: level D, bands of months, so that
each expected band and service can be read off the facts of the test.  A
worker hired on 1 January 2025 has 12 completed months on 1 January 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.services import (
    _band,
    _employer_period,
    _unstated,
    schedule_issue,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.protection.models import (
    ProbationNotice,
)
from italian_payroll_engine.termination.notice.training.models import (
    TrainingExtension,
)
from italian_payroll_engine.termination.notice.types import NoticeStart
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_D = TerminationCause.DISMISSAL
_R = TerminationCause.RESIGNATION
_HIRED = date(2025, 1, 1)
_ACT = date(2026, 1, 1)
_ONE = NoticeBand(levels=("D",), causes=(_D, _R), months=1)


def _rules(*bands: NoticeBand, **changes: object) -> NoticeRules:
    work = load_ccnl("poste-italiane-k700").work_rules
    assert work is not None
    assert work.notice is not None
    base = {
        "bands": bands or (_ONE,),
        "starts": NoticeStart.DAY_AFTER,
        "probation_notice": None,
    }
    return work.notice.model_copy(update=base | changes)


def _worker(rules: NoticeRules, **changes: object) -> NoticeTerms:
    facts: dict[str, object] = {
        "rules": rules,
        "seniority": SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        "hired_on": _HIRED,
        "ended_on": _ACT,
        "ended_by": _D,
        "roles": frozenset(),
    }
    return _terms(**(facts | changes))


def _asked(effect: EventEffect | None) -> tuple[str, str | None] | None:
    if effect is None:
        return None
    (issue,) = effect.issues
    return issue.code, issue.fact


def _message(effect: EventEffect | None) -> str:
    assert effect is not None
    (issue,) = effect.issues
    return issue.message


def test_a_rule_of_former_service_asks_the_operaio_months() -> None:
    """A category with a share of former service needs the months served."""
    rules = _rules(prior_operaio_shares={"impiegato": Decimal("0.5")})
    terms = _worker(rules, category=WorkerCategory.IMPIEGATO)

    effect = _unstated(terms)

    assert _asked(effect) == ("notice_former_service_unknown", "seniority")
    assert _message(effect).startswith(
        "the notice credits part of the former operaio service; state "
        "SeniorityFact.operaio_months"
    )


def test_an_unstated_service_names_the_seniority() -> None:
    """The band depends on the service of the worker."""
    terms = _worker(_rules(), seniority=None)

    effect = _unstated(terms)

    assert _asked(effect) == ("notice_seniority_unknown", "seniority")
    assert _message(effect).startswith("the notice band depends on the service")


@pytest.mark.parametrize(
    ("category", "expected"),
    [
        (WorkerCategory.OPERAIO, ("notice_training_unknown", "training_hours")),
        (WorkerCategory.IMPIEGATO, None),
    ],
)
def test_training_hours_are_asked_of_the_categories_extended(
    category: WorkerCategory, expected: tuple[str, str] | None
) -> None:
    """An extension of the operai alone does not concern an impiegato."""
    extension = TrainingExtension(
        levels=("D",), categories=(WorkerCategory.OPERAIO,), months=1
    )
    terms = _worker(
        _rules(training_extensions=(extension,)), category=category, ended_by=_R
    )

    effect = _unstated(terms, _R)

    assert _asked(effect) == expected
    if expected is not None:
        assert _message(effect).startswith(
            "the CCNL lengthens the resignation notice after the training "
            "the employer gave"
        )


def test_a_fixed_term_of_one_day_has_consistent_dates() -> None:
    """A term on the day of the hire does not precede it."""
    ratio = load_ccnl("universita-aran").work_rules
    assert ratio is not None
    assert ratio.notice is not None
    rules = _rules(
        fixed_term_contract_notice=ratio.notice.fixed_term_contract_notice,
        fixed_term_resignation=None,
    )
    terms = _worker(
        rules,
        fixed_term=FixedTerm(term_ends_on=_HIRED),
        permanent=False,
        ended_on=_HIRED,
    )

    assert _unstated(terms) is None


@pytest.mark.parametrize(
    ("term_end", "expected"),
    [(None, ("notice_term_unknown", "term_ends_on")), (date(2026, 2, 1), None)],
    ids=["unknown_term", "known_term"],
)
def test_resignation_notice_bounded_by_the_term_requires_its_date(
    term_end: date | None, expected: tuple[str, str | None] | None
) -> None:
    """Alimentari PMI art. 58 caps the notice at the agreed end of the contract."""
    work = load_ccnl("alimentari-pmi-unionalimentari").work_rules
    assert work is not None
    assert work.notice is not None
    clause = work.notice.fixed_term_resignation
    assert clause is not None
    terms = _worker(
        _rules(fixed_term_resignation=clause),
        fixed_term=FixedTerm(term_ends_on=term_end),
        permanent=False,
        ended_by=_R,
    )

    effect = _unstated(terms, _R)

    assert _asked(effect) == expected
    if term_end is None:
        assert _message(effect).startswith(
            "the notice of a fixed-term worker who resigns may not run past "
            "the agreed term (FixedTerm.term_ends_on)"
        )


@pytest.mark.parametrize(
    ("roles", "expected"),
    [
        (frozenset({"capo"}), None),
        (frozenset(), ("notice_category_unknown", "category")),
    ],
    ids=["holds_the_role", "does_not"],
)
def test_the_category_is_asked_when_every_open_band_names_one(
    roles: frozenset[str], expected: tuple[str, str] | None
) -> None:
    """A band of a role without categories is open to its holder alone."""
    of_operai = _ONE.model_copy(update={"categories": (WorkerCategory.OPERAIO,)})
    of_capo = _ONE.model_copy(update={"roles": ("capo",), "months": 2})
    terms = _worker(_rules(of_capo, of_operai), roles=roles)

    effect = _unstated(terms)

    assert _asked(effect) == expected
    if expected is not None:
        assert _message(effect).startswith(
            "the CCNL sets the notice of the level by the category of the worker"
        )


def test_unknown_regime_explains_that_the_subsector_selects_notice() -> None:
    """The employer's subsector picks the notice regime."""
    effect = _unstated(_worker(_rules(), regime_unknown=True))

    assert _message(effect).startswith(
        "the CCNL sets the notice by the regime the employer applies "
        "(EmployerProfile.subsector)"
    )


def test_unknown_weekly_hours_explains_that_hours_select_notice() -> None:
    """A band below 24 weekly hours cannot be selected without the hours."""
    band = NoticeBand(levels=("D",), causes=(_D,), months=1, weekly_hours_below=24)

    effect = _unstated(_worker(_rules(band), weekly_hours=None))

    assert _message(effect).startswith(
        "the CCNL sets the notice by the weekly hours of the worker "
        "(Employment.weekly_hours)"
    )


def test_unknown_roles_explains_that_role_selects_notice() -> None:
    """A role-specific band needs the roles of the worker at that level."""
    band = NoticeBand(levels=("D",), causes=(_D,), months=1, roles=("capo",))

    effect = _unstated(_worker(_rules(band), roles=None))

    assert _message(effect).startswith(
        "the CCNL sets the notice of the level by the role of the worker "
        "(Employment.roles)"
    )


@pytest.mark.parametrize(
    ("hired", "term_end", "explanation"),
    [
        (
            None,
            _ACT,
            "the start of the fixed-term contract (EmploymentPeriod.started_on)",
        ),
        (
            _HIRED,
            None,
            "the agreed end of the fixed-term contract (FixedTerm.term_ends_on)",
        ),
        (_ACT, _HIRED, "the agreed end of the fixed-term contract precedes its start"),
    ],
    ids=["missing_start", "missing_term", "reversed_dates"],
)
def test_contract_date_issue_explains_which_date_needs_correction(
    hired: date | None, term_end: date | None, explanation: str
) -> None:
    """The fixed-term ratio needs both dates, in chronological order."""
    work = load_ccnl("universita-aran").work_rules
    assert work is not None
    assert work.notice is not None
    ratio = work.notice.fixed_term_contract_notice
    assert ratio is not None
    terms = _worker(
        _rules(fixed_term_contract_notice=ratio),
        hired_on=hired,
        fixed_term=FixedTerm(term_ends_on=term_end),
        permanent=False,
    )

    assert _message(_unstated(terms)).startswith(explanation)


def _death_rules() -> NoticeRules:
    """One month below five years of service, four months beyond.

    Returns:
        The rules with a conventional minimum of five years on a death.
    """
    short = NoticeBand(levels=("D",), causes=(_D,), up_to_months=59, months=1)
    long = NoticeBand(levels=("D",), causes=(_D,), months=4)
    return _rules(short, long, death_minimum_service_years=5)


@pytest.mark.parametrize(
    ("cause", "survivor", "months", "notice"),
    [
        (TerminationCause.DEATH, True, 60, 4),
        (TerminationCause.DEATH, False, 12, 1),
        (TerminationCause.DEATH, None, 12, 1),
        (_D, None, 12, 1),
    ],
    ids=["eligible_survivor", "no_survivor", "survivor_unstated", "dismissal"],
)
def test_the_conventional_minimum_is_for_a_death_with_an_eligible_survivor(
    cause: TerminationCause, survivor: bool | None, months: int, notice: int
) -> None:
    """Five years are 60 months, against the 12 actually served."""
    terms = _worker(_death_rules(), eligible_death_survivor=survivor, ended_by=cause)

    found = _band(NoticeIndemnityEvent(_ACT), terms, cause)

    assert not isinstance(found, EventEffect)
    assert (found[0].months, found[1]) == (notice, months)


def test_an_unstated_ground_is_asked_when_every_band_has_one() -> None:
    """No band without a ground: the ground selects it."""
    grounded = _ONE.model_copy(update={"grounds": (DismissalGround.CLOSURE,)})

    found = _band(NoticeIndemnityEvent(_ACT), _worker(_rules(grounded)))

    assert isinstance(found, EventEffect)
    assert _asked(found) == ("notice_dismissal_ground_unknown", "dismissal_ground")
    assert _message(found).startswith(
        "the CCNL sets the notice of a dismissal by its ground "
        "(EmploymentPeriod.dismissal_ground)"
    )


def test_scheduled_hours_name_the_work_pattern() -> None:
    """A notice in scheduled weeks cannot be priced without the schedule."""
    band = NoticeBand(levels=("D",), causes=(_D,), days=14, scheduled_hours=True)

    effect = schedule_issue(band, _worker(_rules(band)))

    assert _asked(effect) == ("notice_work_pattern_unknown", "work_pattern")
    assert _message(effect).startswith(
        "the notice requires the scheduled hours of each weekday "
        "(Employment.work_pattern.weekday_hours)"
    )


def _period(
    terms: NoticeTerms, leave_ended_on: date | None = None
) -> tuple[date, date, int | str]:
    event = NoticeIndemnityEvent(_ACT, maternity_leave_ended_on=leave_ended_on)
    found = _employer_period(event, terms, _D, terms.ended_on or _ACT)
    assert not isinstance(found, EventEffect)
    return found[0].first_day, found[0].last_day, found[1]


def test_an_unstated_role_within_the_probation_is_asked() -> None:
    """A clause of a role cannot be read without the roles."""
    clause = ProbationNotice(role="fuori_sede", days=3)
    terms = _worker(_rules(probation_notice=clause), probation_until=_ACT, roles=None)

    found = _employer_period(NoticeIndemnityEvent(_ACT), terms, _D, _ACT)

    assert isinstance(found, EventEffect)
    assert _asked(found) == ("notice_probation_role_unknown", "roles")


def test_the_probation_notice_replaces_that_of_the_band() -> None:
    """Three calendar days from the day after an act within the probation."""
    terms = _worker(
        _rules(probation_notice=ProbationNotice(days=3)), probation_until=_ACT
    )

    assert _period(terms) == (date(2026, 1, 2), date(2026, 1, 4), "probation")


def test_the_end_of_the_training_has_its_own_notice() -> None:
    """Thirty days from the day after the last day of training, 31 January."""
    terms = _worker(
        _rules(apprentice_end_days=30),
        training_ended_on=date(2026, 1, 31),
        ended_on=date(2026, 1, 31),
        permanent=True,
    )

    assert _period(terms) == (date(2026, 2, 1), date(2026, 3, 2), "apprentice_end")


def test_dismissal_before_training_ends_keeps_the_ordinary_notice() -> None:
    """An end before 31 January takes the ordinary month from the act."""
    terms = _worker(
        _rules(apprentice_end_days=30),
        training_ended_on=date(2026, 1, 31),
        ended_on=date(2026, 1, 30),
    )

    assert _period(terms) == (date(2026, 1, 2), date(2026, 2, 1), 12)


def test_employer_period_uses_the_death_band_when_one_exists() -> None:
    """The two months for death run to 1 March, not the dismissal's 1 February."""
    death = TerminationCause.DEATH
    band = NoticeBand(levels=("D",), causes=(death,), months=2)
    terms = _worker(_rules(_ONE, band), ended_by=death)

    found = _employer_period(NoticeIndemnityEvent(_ACT), terms, death, _ACT)

    assert not isinstance(found, EventEffect)
    assert found[0].last_day == date(2026, 3, 1)


def test_dismissal_notice_rounds_up_the_fixed_term_block() -> None:
    """University art. 105: 16 agreed days are one 15-day block and a partial one."""
    work = load_ccnl("universita-aran").work_rules
    assert work is not None
    assert work.notice is not None
    ratio = work.notice.fixed_term_contract_notice
    assert ratio is not None
    hired = date(2025, 12, 18)
    terms = _worker(
        _rules(fixed_term_contract_notice=ratio),
        hired_on=hired,
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        fixed_term=FixedTerm(term_ends_on=date(2026, 1, 2)),
        permanent=False,
    )

    assert _period(terms) == (date(2026, 1, 2), date(2026, 1, 3), 0)


@pytest.mark.parametrize(
    ("effective_on", "first_day"),
    [(date(2026, 1, 2), date(2026, 1, 2)), (_ACT, date(2026, 1, 5))],
    ids=["before_effective_date", "on_effective_date"],
)
def test_notice_start_rule_applies_from_its_effective_date(
    effective_on: date, first_day: date
) -> None:
    """Thursday's act starts on Friday under the old rule, Monday under the new."""
    terms = _worker(_rules(starts=NoticeStart.MONDAY, starts_from=effective_on))

    assert _period(terms)[0] == first_day


def test_next_working_week_opens_on_the_first_scheduled_weekday() -> None:
    """Tuesday is the first working day; two calendar weeks end on Monday."""
    band = NoticeBand(
        levels=("D",),
        causes=(_D,),
        days=14,
        scheduled_hours=True,
        starts=NoticeStart.NEXT_WORKING_WEEK,
    )
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (0, 8, 8, 8, 8, 0, 0))))
    terms = _worker(_rules(band), work_pattern=pattern)

    assert _period(terms)[:2] == (date(2026, 1, 6), date(2026, 1, 19))


def test_a_permanent_worker_keeps_the_band_under_a_fixed_term_ratio() -> None:
    """The ratio of days of a fixed term does not touch an open-ended one."""
    work = load_ccnl("universita-aran").work_rules
    assert work is not None
    assert work.notice is not None
    ratio = work.notice.fixed_term_contract_notice
    terms = _worker(_rules(fixed_term_contract_notice=ratio))

    assert _period(terms) == (date(2026, 1, 2), date(2026, 2, 1), 12)


@pytest.mark.parametrize(
    ("cause", "term_end", "last_day"),
    [
        (_D, date(2025, 1, 16), date(2025, 1, 12)),
        (_R, date(2025, 1, 31), date(2025, 1, 11)),
        (_R, date(2025, 1, 14), date(2025, 2, 10)),
    ],
    ids=["dismissal_rounds_up", "resignation_halves", "no_blocks_keeps_band"],
)
def test_fixed_term_ratio_selects_the_employer_period(
    cause: TerminationCause, term_end: date, last_day: date
) -> None:
    """Sixteen days give two blocks; 31 give one halved resignation day.

    Fourteen days give no completed resignation block, so the one-month
    service band remains in force.
    """
    work = load_ccnl("universita-aran").work_rules
    assert work is not None
    assert work.notice is not None
    ratio = work.notice.fixed_term_contract_notice
    assert ratio is not None
    act = date(2025, 1, 10)
    terms = _worker(
        _rules(fixed_term_contract_notice=ratio),
        fixed_term=FixedTerm(term_ends_on=term_end),
        permanent=False,
        ended_on=act,
        ended_by=cause,
    )

    found = _employer_period(NoticeIndemnityEvent(act), terms, cause, act)

    assert not isinstance(found, EventEffect)
    assert (found[0].first_day, found[0].last_day, found[1]) == (
        date(2025, 1, 11),
        last_day,
        0,
    )


def test_a_dismissal_soon_after_the_maternity_leave_is_doubled() -> None:
    """Fourteen days doubled are 28, for an act one day after the leave."""
    band = NoticeBand(levels=("D",), causes=(_D,), days=14)
    terms = _worker(_rules(band, doubled_after_maternity_days=30))

    assert _period(terms, date(2025, 12, 31)) == (
        date(2026, 1, 2),
        date(2026, 1, 29),
        12,
    )
