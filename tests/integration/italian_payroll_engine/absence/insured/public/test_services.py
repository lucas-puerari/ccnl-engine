"""The choice of the payer and the pay a day of leave loses in each base."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.public.rules import PublicPay, PublicPayer
from italian_payroll_engine.absence.insured.public.services import post_public_leave
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.unit.italian_payroll_engine.absence.insured.public.builders import context

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_BORN = date(2025, 6, 1)
_TAKEN = ParentalLeaveTaken(0, 0, 0)

_LEAVES: dict[str, WorkEvent] = {
    "maternity": MaternityLeaveEvent(_WEEK[0], _WEEK[-1]),
    "paternity": PaternityLeaveEvent(_WEEK),
    "parental": ParentalLeaveEvent(_WEEK[0], _WEEK[-1], _BORN, _TAKEN),
    "parental-by-the-hour": HourlyParentalLeaveEvent(
        (LeaveHours(_WEEK[0], Decimal("3.6")),), _BORN, _TAKEN, Decimal("7.2")
    ),
    "violence": GenderViolenceLeaveEvent(days=_WEEK),
    "permits": DisabilityPermitEvent(_WEEK[:3]),
    "child-sickness": AbsenceEvent(
        _WEEK[0],
        Decimal(36),
        end_date=_WEEK[-1],
        working_days=5,
        reason="child_sickness",
    ),
}


@pytest.mark.parametrize("event", _LEAVES.values(), ids=_LEAVES)
def test_without_a_clause_nothing_is_posted(
    event: WorkEvent, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The run is that of a month of work, and says the clause is not read."""

    def unread(_payer: PublicPayer, _leave: str) -> None:
        return None

    monkeypatch.setattr(PublicPayer, "clause", unread)
    result, worked = (
        commercio_run(
            *events,
            ccnl_id="sanita-aran",
            level_code="PROFESSIONISTI",
            category=WorkerCategory.IMPIEGATO,
            roles=frozenset({"infermiere"}),
            month=3,
        )
        for events in ((event,), ())
    )

    (issue,) = (i for i in result.issues if i.code == "public_leave_clause_unread")
    assert (issue.status.value, str(issue.cause)) == ("incomplete", "rule")
    assert result.period_net == worked.period_net
    assert len(result.pay_items) == len(worked.pay_items)


def test_the_extraordinary_leave_asks_no_clause(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The law sets it: 478.78 for five days of a last pay of 2,298.21."""
    monkeypatch.setattr(PublicPayer, "clause", lambda _payer, _leave: None)
    leave = ExtraordinaryLeaveEvent(
        _WEEK[0], _WEEK[-1], last_fixed_pay=Decimal("2298.21")
    )

    result = commercio_run(
        leave,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere"}),
        month=3,
    )

    (own,) = (i for i in result.pay_items if i.kind == "absence_integration_item")
    assert own.amount == Decimal("478.78")
    (decision,) = (d for d in result.decisions if d.capability == "extraordinary_leave")
    assert decision.reason_code == "public_employer_pays"
    assert decision.inputs["figurative_pay"] == 0


@pytest.mark.parametrize(
    ("paid", "outside", "unsettled", "said"),
    [
        ("80", "0", True, True),
        ("100", "100", True, True),
        ("100", "0", True, False),
        ("80", "0", False, False),
    ],
    ids=["reduced", "outside-the-tfs-base", "paid-whole", "day-stated"],
)
def test_the_notice_on_a_day_no_clause_prices(
    paid: str, outside: str, *, unsettled: bool, said: bool
) -> None:
    """Only a leave whose loss depends on the quota of the day has it."""
    ctx = context()
    insured = present(ctx.insured)
    payer = replace(present(insured.public), day_unsettled=unsettled)
    pay = PublicPay(
        Decimal(5),
        Decimal(100),
        Decimal(paid),
        Decimal(5),
        outside_tfs=Decimal(outside),
    )

    effect = post_public_leave(
        "parental_leave",
        pay,
        (_WEEK[0], _WEEK[-1]),
        None,
        replace(insured, public=payer),
        ctx,
    )

    expected = (
        "public_leave_day_unsettled",
        (
            "the days of leave are deducted by by_26, a reading: the agreement of the "
            "administration does not say what a day without pay takes off "
            "(work_rules.absence_rules); compare the deduction with the quota the "
            "administration applies"
        ),
        "provisional",
        "parental_leave",
        "condition",
        False,
    )
    assert [
        (i.code, i.message, i.status.value, i.capability, str(i.cause), i.blocks)
        for i in effect.issues
    ] == ([expected] if said else [])


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("school", "34.17"),
        ("protected", "0"),
        ("no-pay-terms", "0"),
        ("no-agreement", "0"),
        ("zero-month", "0"),
        ("not-in-quota", "0"),
        ("in-kind", "0"),
    ],
)
def test_only_noncreditable_leave_removes_tfr_only_pay(
    case: str, expected: str
) -> None:
    """Five days deduct 385.11, including 205.00 x 5/30 = 34.17 RPD."""
    ctx = context()
    insured = present(ctx.insured)
    ccnl = load_ccnl("istruzione-ricerca-aran")
    teacher = ccnl.level_by_code("DOCENTE_SECONDARIA")
    rpd = next(a for a in teacher.fixed_allowances if a.code == "RPD_0")
    if case == "not-in-quota":
        rpd = rpd.model_copy(update={"absence_relevant": False})
    if case == "in-kind":
        rpd = rpd.model_copy(update={"in_kind": True})
    chain = MonthlyPayChain(Decimal("2105.69"), Decimal(0), ((rpd, Decimal(205)),))
    if case == "zero-month":
        chain = chain.scaled(Decimal(0))
    month = replace(present(insured.pay), chain=chain)
    effect = post_public_leave(
        "child_sickness",
        PublicPay(
            Decimal(5),
            Decimal("385.11"),
            Decimal(0),
            Decimal(5),
            outside_tfs=Decimal(0) if case == "protected" else Decimal("385.11"),
        ),
        (_WEEK[0], _WEEK[-1]),
        None,
        replace(insured, pay=None if case == "no-pay-terms" else month),
        replace(
            ctx,
            hourly=replace(ctx.hourly, ccnl=None if case == "no-agreement" else ccnl),
        ),
    )
    assert effect.tfr_only_lost == Decimal(expected)
