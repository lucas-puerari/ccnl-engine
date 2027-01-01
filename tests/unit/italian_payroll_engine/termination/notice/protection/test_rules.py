"""The notice the clauses of lavoro domestico shift, clause by clause.

Arts. 12 c. 4 and 40 cc. 1-3 of the CCNL of 28 October 2025.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    DismissalGround,
    LodgingHeating,
    ServiceLodging,
    TerminationCause,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.protection.rules import (
    PROBATION,
    after_maternity,
    halved_housed_notice,
    housed_notice,
    in_probation,
    nil_reason,
    probation_period,
    probation_role_unknown,
    protected_reading,
)
from italian_payroll_engine.termination.notice.resignation.rules import (
    resignation_period,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.termination.notice.test_worker import _terms

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_DAY = date(2026, 3, 10)
_ROLE = "first_hire_other_region"
_ACT = NoticeIndemnityEvent(_DAY)


def _rules(ccnl_id: str = "lavoro-domestico-convivente") -> NoticeRules:
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.notice is not None
    return work.notice


def _domestic(**changes: object) -> NoticeTerms:
    return _terms(**{"rules": _rules(), "roles": frozenset(), "level": "BS", **changes})


@pytest.mark.parametrize(
    ("cause", "configured", "roles", "excluded"),
    [
        (_D, True, frozenset({_ROLE}), True),
        (_D, True, None, False),
        (_D, True, frozenset({"different"}), False),
        (_R, True, frozenset({_ROLE}), False),
        (_D, False, frozenset({_ROLE}), False),
        (_D, None, frozenset({_ROLE}), False),
    ],
)
def test_only_a_configured_and_stated_dismissal_excludes_notice(
    cause: TerminationCause,
    configured: bool | None,
    roles: frozenset[str] | None,
    excluded: bool,
) -> None:
    """The role alone does not affect a worker outside the contractual exclusion."""
    rules = (
        None
        if configured is None
        else _rules().model_copy(
            update={"dismissal_without_notice_role": _ROLE if configured else None}
        )
    )
    terms = _terms(rules=rules, roles=roles)
    expected = "notice_excluded_on_dismissal" if excluded else None
    assert nil_reason(_ACT, terms, cause) == expected


@pytest.mark.parametrize(
    ("enabled", "cause", "ground", "exempt"),
    [
        (True, _R, DismissalGround.INCAPACITY, True),
        (True, _R, None, False),
        (True, _D, DismissalGround.INCAPACITY, False),
        (False, _R, DismissalGround.INCAPACITY, False),
    ],
)
def test_no_notice_for_incapacity_only_on_the_stated_resignation(
    enabled: bool, cause: TerminationCause, ground: DismissalGround | None, exempt: bool
) -> None:
    """The rule is opt-in and does not change dismissals or ordinary resignations."""
    rules = _rules().model_copy(
        update={"incapacity_resignation_without_notice": enabled}
    )
    terms = _terms(rules=rules, ground=ground)
    expected = "notice_excluded_on_incapacity_resignation" if exempt else None
    assert nil_reason(_ACT, terms, cause) == expected


@pytest.mark.parametrize(
    ("until", "within"),
    [(None, False), (date(2026, 3, 9), False), (_DAY, True), (date(2026, 4, 1), True)],
)
def test_the_last_day_of_the_probation_is_within_it(
    until: date | None, within: bool
) -> None:
    """An act received on the last day needs no notice."""
    terms = _domestic(probation_until=until)

    assert in_probation(_ACT, terms) is within
    assert nil_reason(_ACT, terms, _D) == (PROBATION if within else None)


@pytest.mark.parametrize(
    ("changes", "cause", "nil"),
    [
        ({"roles": frozenset({_ROLE})}, _D, False),
        ({"roles": None}, _D, False),
        ({"roles": frozenset({"other"})}, _D, True),
        ({"roles": frozenset({_ROLE}), "just_cause": True}, _D, True),
        ({"roles": frozenset({_ROLE}), "just_cause": None}, _D, True),
        ({"roles": frozenset({_ROLE})}, _R, True),
        (
            {"roles": frozenset({_ROLE}), "rules": _rules("poste-italiane-k700")},
            _D,
            True,
        ),
        ({"roles": frozenset({_ROLE}), "rules": None}, _D, True),
    ],
)
def test_the_notice_within_the_probation_is_of_one_dismissal(
    changes: dict[str, object], cause: TerminationCause, nil: bool
) -> None:
    """Art. 12 c. 4: the first hire from another region, without just cause."""
    terms = _domestic(probation_until=_DAY, **changes)

    assert nil_reason(_ACT, terms, cause) == (PROBATION if nil else None)


def test_the_roles_are_asked_within_the_probation_alone() -> None:
    """Past the probation, or with the roles stated, nothing is missing."""
    assert probation_role_unknown(_ACT, _domestic(probation_until=_DAY, roles=None))
    assert not probation_role_unknown(_ACT, _domestic(probation_until=_DAY))
    assert not probation_role_unknown(_ACT, _domestic(roles=None))


@pytest.mark.parametrize(
    ("received", "first", "last"),
    [
        (_DAY, date(2026, 3, 11), date(2026, 3, 13)),
        (date(2026, 12, 24), date(2026, 12, 25), date(2026, 12, 27)),
    ],
)
def test_the_three_days_run_from_the_day_after_the_act(
    received: date, first: date, last: date
) -> None:
    """Three calendar days include Christmas and the weekend."""
    terms = _domestic(
        probation_until=received,
        roles=frozenset({_ROLE}),
        holidays=load_national_holidays(),
    )
    period = probation_period(NoticeIndemnityEvent(received), terms, _D)

    assert period is not None
    assert (period.first_day, period.last_day) == (first, last)
    assert period.band.days == 3
    assert probation_period(_ACT, _domestic(), _D) is None
    for rules in (None, _rules("poste-italiane-k700")):
        other = _domestic(probation_until=_DAY, rules=rules)
        assert probation_period(_ACT, other, _D) is None


@pytest.mark.parametrize(
    ("ended", "doubled"),
    [
        (None, False),
        (date(2026, 2, 7), False),
        (date(2026, 2, 8), True),
        (date(2026, 3, 9), True),
    ],
)
def test_the_notice_doubles_for_thirty_days_after_the_leave(
    ended: date | None, doubled: bool
) -> None:
    """Art. 40 c. 2: before the 31st day, twice the months and the days."""
    band = NoticeBand(levels=("BS",), causes=(_D,), months=1, days=15)
    act = NoticeIndemnityEvent(_DAY, maternity_leave_ended_on=ended)
    found = after_maternity(band, act, _domestic())

    assert (found.months, found.days) == ((2, 30) if doubled else (1, 15))


def test_a_contract_without_the_clause_doubles_nothing() -> None:
    """No rules, or rules without the days: the band as it is."""
    band = NoticeBand(levels=("BS",), causes=(_D,), days=15)
    act = NoticeIndemnityEvent(_DAY, maternity_leave_ended_on=date(2026, 3, 1))
    for rules in (None, _rules("poste-italiane-k700")):
        assert after_maternity(band, act, _domestic(rules=rules)) is band


def test_a_housed_worker_reads_the_bands_of_the_dwelling() -> None:
    """Art. 40 c. 3: 30 and 60 days, not doubled after a leave."""
    rules, lodging = _rules(), ServiceLodging(LodgingHeating.CENTRAL)
    housed = housed_notice(rules, lodging)

    assert housed is not None
    assert [b.days for b in housed.bands] == [30, 60]
    assert housed.doubled_after_maternity_days is None
    assert housed.probation_notice == rules.probation_notice
    assert housed_notice(rules, None) is rules
    assert housed_notice(None, lodging) is None
    portieri = _rules("poste-italiane-k700")
    assert housed_notice(portieri, lodging) is portieri


def test_halved_housed_notice_keeps_whole_days() -> None:
    """Synthetic odd bands of 31 and 61 days give 15 and 30 whole days."""
    rules = _rules()
    bands = tuple(
        b.model_copy(update={"days": d})
        for b, d in zip(rules.housed_bands, (31, 61), strict=True)
    )
    housed = rules.model_copy(update={"bands": bands, "housed_bands": bands})
    assert tuple(b.days for b in present(halved_housed_notice(housed)).bands) == (
        15,
        30,
    )


def test_the_housed_bands_are_checked_like_the_others() -> None:
    """Bands of the dwelling that end with a ceiling are refused."""
    rules = _rules()
    data = {**rules.__dict__, "housed_bands": rules.housed_bands[:1]}

    with pytest.raises(ValueError, match="notice"):
        type(rules).model_validate(data)


@pytest.mark.parametrize(
    "changes",
    [
        {"just_cause": True},
        {"protected_parent": False},
        {"ended_by": _D},
        {"rules": _rules("poste-italiane-k700")},
    ],
)
def test_another_indemnity_has_no_reading_to_name(changes: dict[str, object]) -> None:
    """A just cause, another worker, a dismissal and another CCNL name none."""
    stated = {"ended_by": _R, "protected_parent": True, "just_cause": None, **changes}

    assert protected_reading(_domestic(**stated), Decimal(1)) == []


@pytest.mark.parametrize("just_cause", [None, False])
def test_a_protected_resignation_names_both_amounts(just_cause: bool | None) -> None:
    """Art. 25 c. 1: "con le limitazioni ivi indicate", so 754.89 or nothing."""
    terms = _domestic(ended_by=_R, protected_parent=True, just_cause=just_cause)
    (issue,) = protected_reading(terms, Decimal("754.89"))

    assert (issue.code, issue.capability) == (
        "notice_protected_resignation_reading",
        "termination_notice",
    )
    assert issue.message == (
        "754.89 is paid as the notice indemnity of a resignation in the protected "
        "period of a parent (D.Lgs. 151/2001 art. 55 c. 1): the CCNL applies the "
        "law on maternity 'con le limitazioni ivi indicate', and art. 62 of the "
        "decree does not name art. 55 for domestic work; by that reading 0.00 is "
        "owed"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.RULE
    assert issue.blocks is False


@pytest.mark.parametrize(
    ("both", "just_cause", "cause", "nil"),
    [
        (True, False, _R, False),
        (False, False, _R, True),
        (True, True, _R, True),
        (True, None, _R, True),
        (False, False, _D, False),
        (True, False, TerminationCause.DEATH, True),
    ],
)
def test_a_clause_without_a_role(
    both: bool, just_cause: bool | None, cause: TerminationCause, nil: bool
) -> None:
    """FISM art. 27.5: three days of either party, whatever the roles."""
    clause = present(_rules().probation_notice).model_copy(
        update={"role": None, "both_parties": both}
    )
    rules = _rules().model_copy(update={"probation_notice": clause})
    terms = _domestic(
        probation_until=_DAY, roles=None, rules=rules, just_cause=just_cause
    )

    assert nil_reason(_ACT, terms, cause) == (PROBATION if nil else None)
    assert not probation_role_unknown(_ACT, terms)


def test_a_resignation_in_the_probation_has_its_days() -> None:
    """The three days come before the band: Commercio level 4, from the 16th."""
    clause = present(_rules().probation_notice).model_copy(
        update={"role": None, "both_parties": True}
    )
    rules = _rules("commercio-confcommercio").model_copy(
        update={"probation_notice": clause}
    )
    inside = resignation_period(
        _ACT, _terms(rules=rules, level="4", probation_until=_DAY)
    )
    after = resignation_period(_ACT, _terms(rules=rules, level="4"))

    assert inside is not None
    assert (inside.first_day, inside.last_day) == (
        date(2026, 3, 11),
        date(2026, 3, 13),
    )
    assert after is not None
    assert after.first_day == date(2026, 3, 16)
