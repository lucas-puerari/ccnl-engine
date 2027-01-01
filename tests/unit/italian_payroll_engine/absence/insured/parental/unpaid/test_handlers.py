"""Unpaid domestic parental leave removes pay and in-kind accrual from TFR."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.insured.parental.unpaid.handlers import (
    post_unpaid_leave,
)
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    WeeklyHours,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

D = Decimal


@pytest.mark.parametrize(
    ("room", "cash", "kind"),
    [
        ("0", "0", "0"),
        ("35.12", "35.12", "6.66"),
        ("70.23", "70.23", "13.32"),
        ("70.24", "70.23", "13.32"),
    ],
)
def test_only_the_deducted_share_loses_cash_and_board_for_tfr(
    room: str, cash: str, kind: str
) -> None:
    """Domestic CCNL art. 25(7): neither direct nor indirect pay accrues on leave.

    Two days take 1053.39 x 2/30 = 70.23 cash and 199.80 x 2/30 of board
    and lodging. If other absences leave just EUR 35.12 of room, the board
    lost is 199.80 x 35.12 / 1053.39 = 6.66 instead.
    """
    req = replace(
        _req(3, slug="lavoro-domestico-convivente", level="BS", category=None),
        employer=EmployerProfile(headcount=Headcount(1)),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        weekly_hours=WeeklyHours(D(54)),
        contributable_hours=ContributableHours(D(234)),
    )
    ctx = event_context(req)
    terms = present(ctx.insured)
    pay = replace(present(terms.pay), room=D(room))
    terms = replace(terms, pay=pay)
    effect = post_unpaid_leave(
        "parental_leave",
        terms,
        pay,
        (date(2026, 3, 9), date(2026, 3, 10)),
        replace(ctx, insured=terms),
    )
    assert [(i.kind, i.amount, i.quantity) for i in effect.items] == (
        [("absence_deduction", D(cash), D(2))] if D(cash) else []
    )
    assert (effect.tfr_delta, effect.irpef_delta, effect.inps_delta) == (
        -D(cash) - D(kind),
        -D(cash),
        -D(cash),
    )
    assert effect.cover is (DayCover.NOBODY if D(cash) else DayCover.EMPLOYER)
    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "ccnl_treatment_applied",
        D(0),
    )
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["deduction"] == D(cash)
    assert (decision.inputs["first_day"], decision.inputs["last_day"]) == (
        "2026-03-09",
        "2026-03-10",
    )
    assert not effect.issues
