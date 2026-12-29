"""The sickness of the child of a public employee is no unpaid absence."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.public.child.rules import other_absence
from italian_payroll_engine.absence.insured.public.services import unpriced
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.events import AbsenceEvent, PaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_DAY = date(2026, 3, 2)


def _absence(reason: str | None, rate: str | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        _DAY,
        Decimal("7.2"),
        end_date=_DAY,
        working_days=1,
        hourly_rate=None if rate is None else Decimal(rate),
        reason=reason,
    )


@pytest.mark.parametrize(
    ("event", "ccnl_id", "settled_by_the_month"),
    [
        (_absence("child_sickness"), "sanita-aran", False),
        (_absence("child_sickness", "10"), "sanita-aran", True),
        (_absence("child_sickness"), "commercio-confcommercio", True),
        (_absence("child_sickness"), None, True),
        (_absence(None), "sanita-aran", True),
        (PaternityLeaveEvent((_DAY,)), "commercio-confcommercio", False),
    ],
    ids=["public", "caller-rate", "private", "no-ccnl", "no-reason", "no-absence"],
)
def test_the_month_settles_every_other_absence(
    event: object, ccnl_id: str | None, *, settled_by_the_month: bool
) -> None:
    """A clause of the agreement pays the child of a public employee."""
    ccnl = None if ccnl_id is None else load_ccnl(ccnl_id)

    assert other_absence(event, ccnl) is settled_by_the_month


_NO_BASE = CalculationIssue(
    "code",
    "why",
    CalculationStatus.INCOMPLETE,
    capability="nursing_rests",
    cause=IssueCause.RULE,
)


def test_hours_paid_in_part_need_their_hourly_pay() -> None:
    """The issue that blocks the run stays."""
    assert unpriced(_NO_BASE, Decimal("0.8"), Decimal(3)) == [_NO_BASE]


def test_hours_paid_whole_have_a_notice() -> None:
    """What they are worth is taken off and paid back: nothing is blocked."""
    assert unpriced(_NO_BASE, Decimal(1), Decimal(3)) == [
        CalculationIssue(
            code="public_leave_hours_paid_whole",
            message=(
                "3 hours of leave are paid whole: the pay of the month does not "
                "change, but the hours have no amount, because the hourly base of "
                "the agreement is not verified or cannot be derived"
            ),
            status=CalculationStatus.FINAL,
            capability="nursing_rests",
            cause=IssueCause.RULE,
            blocks=False,
        )
    ]


def test_the_paid_days_stay_beside_an_unpaid_absence() -> None:
    """Seventeen days off are 2,298.21 / 26 x 17 = 1,502.68, with or without."""
    child = AbsenceEvent(
        _DAY,
        Decimal(36),
        end_date=date(2026, 3, 6),
        working_days=5,
        reason="child_sickness",
        child_born_on=date(2025, 6, 1),
        child_paid_days_before=0,
    )
    rest = AbsenceEvent(
        date(2026, 3, 9),
        Decimal("122.4"),
        end_date=date(2026, 3, 31),
        working_days=17,
        no_pay_due=False,
        suspends_accrual=False,
    )

    result = commercio_run(
        child,
        rest,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere"}),
        month=3,
    )

    (off,) = (i for i in result.pay_items if i.kind == "absence_deduction")
    assert off.amount == Decimal("1502.68")
