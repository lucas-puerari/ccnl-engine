"""The leaves a CCNL keeps out of the seniority, by their reason."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.named import rules as named_rules
from italian_payroll_engine.absence.named.rules import (
    leave_seniority_issue,
    paid_share_of,
    service_lost,
    suspending_leave,
    tfr_goes_on,
    with_named_leaves,
)
from italian_payroll_engine.absence.paid.models import AbsenceReason
from italian_payroll_engine.absence.policies import FIELD
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, BonusEvent, WorkEvent
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod
from tests.unit.italian_payroll_engine.absence.test_policies import _with_base

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("autoscuole-unasca")
_LEAVE = AbsenceEvent(
    date(2026, 6, 1),
    Decimal(8),
    end_date=date(2026, 6, 29),
    reason="drug_rehabilitation",
)
_SENIORITY = SeniorityFact.since(date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS)


def _context(
    *events: WorkEvent,
    seniority: SeniorityFact | None = _SENIORITY,
    ccnl: object = _CCNL,
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=ccnl),
            request=SimpleNamespace(
                period_id=PeriodId(2026, 6), events=events, seniority=seniority
            ),
        ),
    )


def test_the_named_leave_suspends_the_accrual() -> None:
    """Left out or stated, it is True; the other events are as they were."""
    bonus = BonusEvent(date(2026, 6, 1), Decimal(100))
    other = replace(_LEAVE, reason="other")
    hours = replace(_LEAVE, reason=None, suspends_accrual=False)
    stated = replace(_LEAVE, suspends_accrual=True)

    events = with_named_leaves((bonus, _LEAVE, other, hours, stated), _CCNL)

    assert events == (bonus, stated, other, hours, stated)


@pytest.mark.parametrize("stated", [None, True])
def test_criminal_suspensions_keep_explicit_flags_and_following_events(
    *, stated: bool | None
) -> None:
    """Only a named criminal rule supplies defaults, without trimming the run."""
    ccnl = load_ccnl("istruzione-ricerca-aran")
    event = replace(
        _LEAVE,
        reason="criminal_case_suspension",
        suspends_accrual=stated,
        no_pay_due=stated,
    )
    other = replace(_LEAVE, reason="other")
    events = (event, other)
    expected = replace(event, suspends_accrual=bool(stated), no_pay_due=bool(stated))
    assert with_named_leaves(events, ccnl, "ASSISTENTE") == (expected, other)
    assert with_named_leaves(events, ccnl, "DOCENTE_SECONDARIA") == events
    assert (
        with_named_leaves(events, ccnl.model_copy(update={"work_rules": None}))
        == events
    )
    assert suspending_leave(None, event) is None


@pytest.mark.parametrize(
    ("base", "expected"), [(None, "0.5"), (HourlyBaseMethod.MINIMO_TABELLARE, "0.4")]
)
def test_paid_share_can_apply_to_only_part_of_the_deducted_pay(
    base: HourlyBaseMethod | None, expected: str
) -> None:
    """Half of EUR 1600 is 40% of EUR 2000; half of the full pay is 50%."""
    ccnl = _with_base((), HourlyBaseMethod.GROSS_INCL_ALLOWANCES)
    work = present(ccnl.work_rules)
    rules = present(work.absence_rules)
    reason = AbsenceReason.model_validate({
        "reason": "child_sickness",
        "shares": [{"valid_from": "2026-01-01", "share": "0.5", "base": base}],
        "provenance": present(rules.provenance),
    })
    terms = HourlyTerms(
        ccnl=ccnl.model_copy(
            update={
                "work_rules": work.model_copy(
                    update={
                        "absence_rules": rules.model_copy(
                            update={"reasons": (reason,)}
                        ),
                    }
                )
            }
        ),
        chain=MonthlyPayChain(Decimal(1600), Decimal(400), ()),
    )
    assert paid_share_of(replace(_LEAVE, reason="child_sickness"), terms) == Decimal(
        expected
    )


def test_a_leave_paid_in_part_suspends_nothing() -> None:
    """Confapi names the child sickness for its pay alone."""
    event = replace(_LEAVE, reason="child_sickness", suspends_accrual=False)
    assert with_named_leaves((event,), load_ccnl("metalmeccanico-confapi")) == (event,)


@pytest.mark.parametrize(
    "update", [{"work_rules": None}, {"absence_rules": None}], ids=["work", "absence"]
)
def test_a_ccnl_that_names_none(update: dict[str, None]) -> None:
    """Without the rules the event is as it was."""
    work = _CCNL.work_rules
    assert work is not None
    changed = (
        update
        if "work_rules" in update
        else {"work_rules": work.model_copy(update=update)}
    )
    ccnl = _CCNL.model_copy(update=changed)
    assert with_named_leaves((_LEAVE,), ccnl) == (_LEAVE,)


def test_a_leave_said_to_accrue_is_refused() -> None:
    """The caller cannot contradict the clause."""
    with pytest.raises(InvalidInputError) as error:
        with_named_leaves((replace(_LEAVE, suspends_accrual=False),), _CCNL)
    assert error.value.field == "AbsenceEvent.suspends_accrual"
    assert error.value.feature == "absence"
    assert str(error.value).startswith(
        "AbsenceEvent.suspends_accrual is False for the leave 'drug_rehabilitation', "
        "which the CCNL keeps out of the seniority: leave it out or state True"
    )


def test_the_notice() -> None:
    """It names the leave and its end, and blocks nothing."""
    other = replace(_LEAVE, reason="other")
    issue = leave_seniority_issue(_context(other, _LEAVE))

    assert issue is not None
    assert (issue.code, issue.capability) == ("leave_in_seniority", "seniority")
    assert (issue.status, issue.cause, issue.blocks) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
        False,
    )
    assert issue.message == (
        "the leave 'drug_rehabilitation' ended on 2026-06-29 is out of the "
        "seniority: state Employment.seniority without its months, or the "
        "increments and the notice count them"
    )
    assert issue.source is not None
    assert issue.source.page == "25, 26, 27"


def test_office_leave_suspends_ferie_not_seniority() -> None:
    """A named unpaid office leave keeps service even if it ends mid-month."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    event = replace(_LEAVE, reason="public_union_office")
    (named,) = with_named_leaves((event,), ccnl)
    assert isinstance(named, AbsenceEvent)
    assert named.suspends_accrual is True
    assert tfr_goes_on(ccnl, event) is False
    assert leave_seniority_issue(_context(event, ccnl=ccnl)) is None
    altered = ccnl.work_rules
    assert altered is not None
    assert altered.absence_rules is not None
    reason = altered.absence_rules.reasons[0]
    no_retention = reason.model_copy(update={"retains_seniority": False})
    rules = altered.absence_rules.model_copy(update={"reasons": (no_retention,)})
    changed = ccnl.model_copy(
        update={"work_rules": altered.model_copy(update={"absence_rules": rules})}
    )
    assert leave_seniority_issue(_context(event, ccnl=changed)) is not None


@pytest.mark.parametrize(
    "fields",
    [
        {"retains_seniority": True},
        {"retains_seniority": True, "suspends_accrual": True, "tfr_accrues": True},
    ],
)
def test_retained_seniority_needs_unpaid_leave(fields: dict[str, object]) -> None:
    """A paid or TFR-only absence cannot silently claim this exception."""
    with pytest.raises(ValidationError, match="retained seniority needs"):
        AbsenceReason.model_validate({
            "reason": "office",
            "provenance": RuleProvenance(status=ProvenanceStatus.MISSING),
            **fields,
        })


def test_unpaid_absence_retaining_all_accrual() -> None:
    """An unpaid month may retain every institute and its TFR base."""
    reason = AbsenceReason.model_validate({
        "reason": "parental",
        "accrues_unpaid": True,
        "tfr_accrues": True,
        "provenance": RuleProvenance(status=ProvenanceStatus.MISSING),
    })
    assert reason.accrues_unpaid
    assert reason.tfr_accrues
    with pytest.raises(ValidationError, match="tfr_accrues needs"):
        AbsenceReason.model_validate({
            "reason": "invalid",
            "shares": [{"valid_from": "2026-01-01", "share": "0.5"}],
            "tfr_accrues": True,
            "provenance": RuleProvenance(status=ProvenanceStatus.MISSING),
        })


def test_the_notice_of_a_leave_with_the_tfr() -> None:
    """The notice indemnity keeps the months: the increments alone lose them."""
    event = replace(_LEAVE, reason="suspension_after_leave")
    issue = leave_seniority_issue(_context(event))
    assert issue is not None
    assert issue.message.endswith("without its months, or the increments count them")


def test_no_notice_while_the_leave_may_go_on() -> None:
    """To the last day of the month, or without a seniority to correct."""
    on = replace(_LEAVE, end_date=date(2026, 6, 30))
    assert leave_seniority_issue(_context(on)) is None
    assert leave_seniority_issue(_context(on, _LEAVE)) is not None
    assert leave_seniority_issue(_context(_LEAVE, seniority=None)) is None
    assert leave_seniority_issue(_context()) is None


@pytest.mark.parametrize(
    "fields",
    [
        {},
        {
            "suspends_accrual": True,
            "shares": [{"valid_from": "2026-01-01", "share": "0.5"}],
        },
        {"suspends_accrual": True, "hourly_base": True},
        {"accrues_unpaid": True, "suspends_accrual": True},
    ],
    ids=["none", "both", "strike-out-of-the-seniority", "opposed-accrual"],
)
def test_a_reason_has_one_effect(fields: dict[str, object]) -> None:
    """Paid in part, out of the seniority or at the hourly base."""
    provenance = RuleProvenance(status=ProvenanceStatus.MISSING)
    with pytest.raises(ValidationError, match="one of the four"):
        AbsenceReason.model_validate({
            "reason": "leave",
            "provenance": provenance,
            **fields,
        })


def test_the_tfr_is_of_a_suspending_reason() -> None:
    """A reason paid in part has no TFR of its own."""
    with pytest.raises(
        ValidationError, match="tfr_accrues needs an unpaid accrual reason"
    ):
        AbsenceReason.model_validate({
            "reason": "leave",
            "shares": [{"valid_from": "2026-01-01", "share": "0.5"}],
            "tfr_accrues": True,
            "provenance": RuleProvenance(status=ProvenanceStatus.MISSING),
        })


@pytest.mark.parametrize(
    ("event", "goes_on"),
    [
        (
            AbsenceEvent(date(2026, 6, 1), Decimal(8), reason="suspension_after_leave"),
            True,
        ),
        (
            AbsenceEvent(date(2026, 6, 1), Decimal(8), reason="leave_after_comporto"),
            False,
        ),
        (AbsenceEvent(date(2026, 6, 1), Decimal(8), reason="other"), False),
        (BonusEvent(date(2026, 6, 1), Decimal(100)), False),
    ],
    ids=["suspension", "leave", "unnamed", "bonus"],
)
def test_the_tfr_goes_on_in_the_suspension_alone(
    event: WorkEvent, goes_on: bool
) -> None:
    """Art. 23 A c. 11: past the leave, never during it."""
    assert tfr_goes_on(_CCNL, event) is goes_on
    assert tfr_goes_on(None, event) is False


@pytest.mark.parametrize(
    ("no_pay_due", "months", "field"),
    [(None, 0, "AbsenceEvent.end_date"), (False, 1, "AbsenceEvent.no_pay_due")],
    ids=["too-long", "paid"],
)
def test_an_approved_leave_is_refused_by_name(
    *, no_pay_due: bool | None, months: int, field: str
) -> None:
    """1-29 June is past a cap of no month, within one: the pay then contradicts."""
    event = replace(_LEAVE, no_pay_due=no_pay_due)
    with pytest.raises(InvalidInputError) as error:
        named_rules._approved_leave(event, months)
    assert (error.value.field, error.value.feature) == (field, "absence")


def test_the_base_of_a_share_is_asked_for_the_absence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Half of 1600 of the 2000 deducted: 40%, asked under the absence's name."""
    monkeypatch.setattr(named_rules, "stated_rules", Mock())
    monkeypatch.setattr(
        named_rules,
        "paid_share",
        Mock(return_value=SimpleNamespace(share=Decimal("0.5"), base="minimo")),
    )
    monkeypatch.setattr(
        named_rules,
        "pay_divided",
        Mock(return_value=SimpleNamespace(monthly=Decimal(2000))),
    )
    base = Mock(return_value=SimpleNamespace(monthly=Decimal(1600)))

    share = paid_share_of(_LEAVE, cast("HourlyTerms", SimpleNamespace(base=base)))

    assert share == Decimal("0.4")
    base.assert_called_once_with(date(2026, 6, 1), FIELD, "absence", "minimo")


_VISIT = AbsenceEvent(
    date(2026, 3, 10), Decimal(6), working_days=1, reason="cup_medical_visit"
)


def _hospital_terms(*, radiation: bool = True) -> HourlyTerms:
    """Return 900 a month and, with ``radiation``, 100 of that allowance.

    Returns:
        The terms of a private hospital worker of level D.
    """
    ccnl = load_ccnl("sanita-privata-aiop-aris")
    (allowance,) = (
        a
        for a in ccnl.level_by_code("D").fixed_allowances
        if a.code == "IND_RISCHIO_RADIAZIONI"
    )
    pairs = ((allowance, Decimal(100)),) if radiation else ()
    chain = MonthlyPayChain(Decimal(900), Decimal(0), pairs)
    return HourlyTerms(ccnl=ccnl, chain=chain, pay_chain=chain, level_code="D")


@pytest.mark.census("sanita-privata-aiop-aris")
def test_a_whole_day_of_visit_pays_all_but_the_radiation_allowance() -> None:
    """Art. 34 n. 8: 900 of 1,000, and all of it without the allowance."""
    terms = _hospital_terms()
    assert paid_share_of(_VISIT, terms) == Decimal("0.9")
    assert paid_share_of(_VISIT, _hospital_terms(radiation=False)) == 1
    assert paid_share_of(replace(_VISIT, working_days=None), terms) == 1
    assert paid_share_of(replace(_VISIT, reason="fitness_exam"), terms) == 1


@pytest.mark.census("sanita-privata-aiop-aris")
def test_the_allowances_a_day_without_service_loses() -> None:
    """Only a whole day of the reason that asks for the service."""
    terms = _hospital_terms()
    assert service_lost(_VISIT, terms) == ("IND_RISCHIO_RADIAZIONI",)
    assert service_lost(replace(_VISIT, working_days=None), terms) == ()
    assert service_lost(replace(_VISIT, reason="fitness_exam"), terms) == ()
    assert service_lost(replace(_VISIT, reason=None), terms) == ()
    assert service_lost(_VISIT, HourlyTerms()) == ()
