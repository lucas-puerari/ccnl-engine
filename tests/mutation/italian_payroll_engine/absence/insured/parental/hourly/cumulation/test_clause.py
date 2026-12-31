"""The CCNL rule on the parental leave by the hour.

INPS circ. 152/2015 par. 2.1: the general criterion of art. 32 c. 1-ter
D.Lgs. 151/2001 applies "in assenza di una contrattazione collettiva che
disciplini compiutamente il congedo parentale su base oraria", and with it
the leave by the hour "non può essere fruito nei medesimi giorni in cui il
genitore fruisce di riposi giornalieri per allattamento".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.parental.hourly import handlers
from italian_payroll_engine.absence.insured.parental.hourly.cumulation import (
    validators,
)
from italian_payroll_engine.absence.insured.parental.hourly.handlers import (
    _day_hours,
    _hourly_conditions,
)
from italian_payroll_engine.absence.insured.parental.hourly.models import (
    ParentalHourlyClause,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    NursingRestEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from tests.mutation.italian_payroll_engine.absence.insured.parental.hourly.test_handlers import (  # noqa: E501
    _BORN,
    _leave,
)
from tests.mutation.italian_payroll_engine.absence.insured.parental.test_handlers import (  # noqa: E501
    _run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.agreement.facade import CCNL

_RECORD = RuleProvenance(status=ProvenanceStatus.MISSING)
_COMMERCIO = ("commercio-confcommercio", "4")
_UNRECORDED = ("tessile-pmi-uniontessile", "5")
_CRITERION_NOTICE = "parental_hourly_general_criterion"


@pytest.mark.parametrize(
    ("agreement", "from_day", "rest_days", "rejected"),
    [
        (False, 3, (2, 3), 2),
        (False, 3, (3,), None),
        (False, 4, (2, 3), 2),
        (False, 4, (4,), None),
        (None, 4, (2,), None),
        (True, 4, (2,), None),
        (False, None, (2,), None),
    ],
)
def test_only_overlap_under_the_general_criterion_is_rejected(
    agreement: bool | None,
    from_day: int | None,
    rest_days: tuple[int, ...],
    rejected: int | None,
) -> None:
    """The effective date lifts the restriction only for its own and later days."""
    clause = (
        None
        if from_day is None
        else ParentalHourlyClause(
            day_hours=Decimal(6),
            effective_from=date(2026, 3, from_day),
            provenance=_RECORD,
        )
    )
    leave = replace(_leave(2, 3), local_hourly_agreement=agreement)
    allowed = replace(leave, local_hourly_agreement=True)
    rests = NursingRestEvent(
        tuple(LeaveHours(date(2026, 3, day), Decimal(2)) for day in rest_days), _BORN
    )
    unrelated = SimpleNamespace(hours=(LeaveHours(date(2026, 3, 2), Decimal(2)),))
    events = (allowed, unrelated, rests, leave)
    if rejected is None:
        validators.check_cumulation(iter(events), clause)
    else:
        with pytest.raises(InvalidInputError) as caught:
            validators.check_cumulation(iter(events), clause)
        assert (caught.value.code, caught.value.field, caught.value.feature) == (
            "invalid_input",
            "HourlyParentalLeaveEvent.hours",
            "parental_leave",
        )
        assert date(2026, 3, rejected).isoformat() in str(caught.value)


@pytest.mark.parametrize(
    ("clause", "day", "own"),
    [
        (ParentalHourlyClause(provenance=_RECORD), date(2026, 3, 2), False),
        (
            ParentalHourlyClause(day_hours=Decimal(6), provenance=_RECORD),
            date(2026, 3, 2),
            True,
        ),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6),
                effective_from=date(2026, 8, 7),
                provenance=_RECORD,
            ),
            date(2026, 8, 6),
            False,
        ),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6),
                effective_from=date(2026, 8, 7),
                provenance=_RECORD,
            ),
            date(2026, 8, 7),
            True,
        ),
    ],
)
def test_the_hours_of_the_ccnl_apply_from_their_date(
    clause: ParentalHourlyClause, day: date, own: bool
) -> None:
    """No hours set, or before the clause: the general criterion."""
    assert clause.sets_hours_on(day) is own


@pytest.mark.census("commercio-confcommercio")
def test_a_silent_ccnl_applies_the_criterion() -> None:
    """Commercio sets no hourly rule: the limitation does not concern it."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.parental_hourly is not None
    assert work.parental_hourly.day_hours is None
    leave = replace(_leave(2, 3), local_hourly_agreement=False)
    result = _run(leave, ccnl_id=_COMMERCIO[0], level_code=_COMMERCIO[1])
    assert _CRITERION_NOTICE not in {issue.code for issue in result.issues}


def test_an_unrecorded_ccnl_explains_the_used_criterion() -> None:
    """An absent rule gives a notice, independent of the income threshold."""
    limitations, (notice,) = _hourly_conditions(None, unpublished=False)
    assert not limitations
    assert notice.code == _CRITERION_NOTICE
    assert not notice.blocks
    assert "general criterion" in notice.message
    recorded = ParentalHourlyClause(provenance=_RECORD)
    assert _hourly_conditions(recorded, unpublished=True) == (
        ("parental_income_condition",),
        (),
    )


@pytest.mark.census("commercio-confcommercio")
def test_no_hourly_leave_on_a_day_of_nursing_rest() -> None:
    """Under the criterion a day holding both is rejected."""
    leave = replace(_leave(2, 3), local_hourly_agreement=False)
    rests = NursingRestEvent((LeaveHours(date(2026, 3, 3), Decimal(2)),), _BORN)
    with pytest.raises(InvalidInputError, match="nursing rest"):
        _run(leave, rests, ccnl_id=_COMMERCIO[0], level_code=_COMMERCIO[1])


@pytest.mark.parametrize(
    ("agreement", "ccnl"),
    [
        (None, _COMMERCIO),
        (True, _COMMERCIO),
        (False, _UNRECORDED),
    ],
    ids=["agreement-unknown", "local-agreement", "ccnl-unrecorded"],
)
def test_the_check_needs_the_criterion(
    agreement: bool | None, ccnl: tuple[str, str]
) -> None:
    """An agreement that may allow it, or an unrecorded CCNL: not rejected."""
    leave = replace(_leave(2, 3), local_hourly_agreement=agreement)
    rests = NursingRestEvent((LeaveHours(date(2026, 3, 9), Decimal(2)),), _BORN)
    other_day = _run(leave, rests, ccnl_id=ccnl[0], level_code=ccnl[1])
    assert other_day.period_gross > 0
    same = NursingRestEvent((LeaveHours(date(2026, 3, 3), Decimal(2)),), _BORN)
    assert _run(leave, same, ccnl_id=ccnl[0], level_code=ccnl[1]).period_gross > 0


@pytest.mark.parametrize(
    ("clause", "part_time", "hours"),
    [
        (None, None, None),
        (ParentalHourlyClause(provenance=_RECORD), None, None),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6),
                effective_from=date(2026, 3, 3),
                provenance=_RECORD,
            ),
            None,
            None,
        ),
        (
            ParentalHourlyClause(day_hours=Decimal(6), provenance=_RECORD),
            None,
            Decimal(6),
        ),
        (
            ParentalHourlyClause(day_hours=Decimal(6), provenance=_RECORD),
            Decimal("0.5"),
            Decimal(6),
        ),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6), part_time_scaled=True, provenance=_RECORD
            ),
            Decimal("0.5"),
            Decimal(3),
        ),
        (
            ParentalHourlyClause(
                day_hours=Decimal(6), part_time_scaled=True, provenance=_RECORD
            ),
            None,
            Decimal(6),
        ),
    ],
)
def test_the_hours_of_a_day_of_leave(
    clause: ParentalHourlyClause | None,
    part_time: Decimal | None,
    hours: Decimal | None,
) -> None:
    """In force on the first day, 2 March; scaled for a part time if the CCNL says."""
    terms = SimpleNamespace(hourly_clause=clause, part_time=part_time)
    assert _day_hours(_leave(2, 3), cast("InsuredTerms", terms)) == hours


@pytest.mark.census("commercio-confcommercio")
def test_the_run_makes_the_days_with_the_ccnl_hours(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Six hours a day of leave: four hours on 2 and 3 March, then 4 on the 4th."""
    monkeypatch.setattr(handlers, "_day_hours", lambda *_: Decimal(6))
    leave = replace(_leave(2, 3, 4), local_hourly_agreement=False)
    result = _run(leave, ccnl_id=_COMMERCIO[0], level_code=_COMMERCIO[1])
    (item,) = (i for i in result.pay_items if i.kind == "maternity_item")
    assert item.absence_days == 2
    assert _CRITERION_NOTICE not in {issue.code for issue in result.issues}


def test_the_run_surfaces_the_unrecorded_rule(monkeypatch: pytest.MonkeyPatch) -> None:
    """The notice from the hourly handler reaches the result without blocking."""

    def without_hourly_rule(_repo: BundledKnowledgeRepository, slug: str) -> CCNL:
        ccnl = load_ccnl(slug)
        assert ccnl.work_rules is not None
        work = ccnl.work_rules.model_copy(update={"parental_hourly": None})
        return ccnl.model_copy(update={"work_rules": work})

    monkeypatch.setattr(BundledKnowledgeRepository, "load_ccnl", without_hourly_rule)
    leave = replace(_leave(2, 3), local_hourly_agreement=False)
    result = _run(leave, ccnl_id=_COMMERCIO[0], level_code=_COMMERCIO[1])
    (notice,) = (i for i in result.issues if i.code == _CRITERION_NOTICE)
    assert not notice.blocks


def test_an_aran_ccnl_makes_the_days_with_its_six_hours() -> None:
    """Università: 6 hours from 19 January 2024; 4 + 4 + 4 are 2 days, 4 + 4 none."""
    ccnl, level = "universita-aran", "COLLABORATORE"

    result = _run(_leave(2, 3, 4), ccnl_id=ccnl, level_code=level)

    (decision,) = (d for d in result.decisions if d.capability == "parental_leave")
    # Twelve hours of days of 8 are 1.5 daily quotas of 2,132.25 / 30, paid 80%.
    assert decision.reason_code == "public_employer_pays"
    assert decision.inputs["deduction"] == Decimal("106.61")
    assert decision.amount == Decimal("85.29")
    with pytest.raises(InvalidInputError, match="whole days of leave of 6 hours"):
        _run(_leave(2, 3), ccnl_id=ccnl, level_code=level)


@pytest.mark.parametrize(
    ("clause", "day", "criterion"),
    [
        (ParentalHourlyClause(provenance=_RECORD), date(2026, 3, 2), True),
        (
            ParentalHourlyClause(regulated=True, provenance=_RECORD),
            date(2026, 3, 2),
            False,
        ),
        (
            ParentalHourlyClause(day_hours=Decimal(6), provenance=_RECORD),
            date(2026, 3, 2),
            False,
        ),
        (
            ParentalHourlyClause(
                regulated=True, effective_from=date(2026, 3, 3), provenance=_RECORD
            ),
            date(2026, 3, 2),
            True,
        ),
        (
            ParentalHourlyClause(
                regulated=True, effective_from=date(2026, 3, 3), provenance=_RECORD
            ),
            date(2026, 3, 3),
            False,
        ),
    ],
)
def test_the_criterion_applies_without_regulation(
    clause: ParentalHourlyClause, day: date, criterion: bool
) -> None:
    """Art. 32 c. 1-ter: "In caso di mancata regolamentazione [...] delle modalità"."""
    assert clause.criterion_on(day) is criterion


def test_the_hours_of_a_month_are_hours_of_the_ccnl() -> None:
    """174 hours a month: no general criterion, and not beside a day's own."""
    clause = ParentalHourlyClause(month_hours=Decimal(174), provenance=_RECORD)
    assert clause.sets_hours_on(date(2026, 3, 2))
    assert not clause.criterion_on(date(2026, 3, 2))
    with pytest.raises(ValueError, match="a day of leave or of a month of it"):
        ParentalHourlyClause(
            month_hours=Decimal(174), day_hours=Decimal(6), provenance=_RECORD
        )


def test_a_regulated_ccnl_takes_the_average_day() -> None:
    """No hours of its own: a day of leave is the average daily hours."""
    terms = SimpleNamespace(
        hourly_clause=ParentalHourlyClause(regulated=True, provenance=_RECORD),
        part_time=Decimal("0.5"),
    )
    assert _day_hours(_leave(2, 3), cast("InsuredTerms", terms)) == Decimal(8)


def test_federmeccanica_takes_blocks_of_two_hours() -> None:
    """Blocks of 2 hours, art. 5: four of them on an 8-hour day are one day."""
    leave = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, d), Decimal(2)) for d in (2, 3, 4, 5)),
        _BORN,
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        protection_ended_on=date(2025, 9, 1),
        local_hourly_agreement=False,
    )
    rests = NursingRestEvent((LeaveHours(date(2026, 3, 3), Decimal(2)),), _BORN)
    result = _run(leave, rests)
    (item,) = (
        i
        for i in result.pay_items
        if i.kind == "maternity_item" and "evt0" in i.item_id
    )
    assert item.absence_days == 1
