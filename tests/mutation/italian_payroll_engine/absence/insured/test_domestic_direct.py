"""Leaves INPS pays the domestic worker itself, and the unpaid parental leave.

D.L. 663/1979 art. 1 c. 6 and the CCNL lavoro domestico of 28 October 2025,
art. 25 c. 7.  Level BS live-in: 1053.39 a month, a day a thirtieth.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.accrual.rules import unaccrued_days
from italian_payroll_engine.absence.insured.injury.models import (
    InjuryExtraMonthBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.models import InsuredAbsenceRules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

_LIVE_IN = "lavoro-domestico-convivente"
_DAYS = (date(2026, 3, 9), date(2026, 3, 10))
_PARENTAL = ParentalLeaveEvent(
    _DAYS[0], _DAYS[1], date(2025, 12, 1), ParentalLeaveTaken(0, 0, 0)
)


@pytest.mark.parametrize(
    ("event", "capability", "tfr"),
    [
        (MaternityLeaveEvent(*_DAYS), "maternity_leave", "92.83"),
        (PaternityLeaveEvent(_DAYS), "paternity_leave", "92.83"),
        (GenderViolenceLeaveEvent(days=_DAYS), "gender_violence_leave", "92.83"),
        (_PARENTAL, "parental_leave", "86.64"),
    ],
    ids=["maternity", "paternity", "violence", "parental"],
)
def test_two_days_are_deducted_and_nothing_is_paid(
    event: WorkEvent, capability: str, tfr: str
) -> None:
    """1053.39 x 2 / 30 = 70.23 off; the month of TFR stays whole.

    The unpaid leave takes its days off the TFR too, board and lodging
    included: (1253.19 - 70.23 - 13.32) / 13.5 = 86.64.
    """
    result = domestic_month(
        _LIVE_IN, "BS", 3, event, period=EmploymentPeriod(date(2025, 1, 1))
    )
    paid = [
        (i.kind, i.amount, i.quantity) for i in result.pay_items if "_evt" in i.item_id
    ]
    (decision,) = (d for d in result.decisions if d.capability == capability)

    assert paid == [("absence_deduction", Decimal("70.23"), Decimal(2))]
    assert [i.amount for i in result.pay_items if i.kind == "tfr_accrual_item"] == [
        Decimal(tfr)
    ]
    assert decision.reason_code == "ccnl_treatment_applied"
    assert decision.amount == Decimal(0)
    assert decision.inputs["indemnity_advanced"] == "no"
    assert not [i.code for i in result.issues if "base" in i.code]


def test_the_unpaid_leave_accrues_nothing_under_its_clause_alone() -> None:
    """The days of a parental leave count only with a contract that says so."""
    assert unaccrued_days([_PARENTAL], load_ccnl(_LIVE_IN)) == set(_DAYS)
    commercio = load_ccnl("commercio-confcommercio")
    assert unaccrued_days([_PARENTAL], commercio) == frozenset()
    assert unaccrued_days([_PARENTAL]) == frozenset()
    bare = commercio.model_copy(update={"work_rules": None})
    assert unaccrued_days([_PARENTAL], bare) == frozenset()


def _insured(ccnl_id: str = _LIVE_IN) -> InsuredAbsenceRules:
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.insured_absence is not None
    return work.insured_absence


@pytest.mark.parametrize(
    ("name", "ccnl_id"),
    [
        ("maternity", "commercio-confcommercio"),
        ("paternity", "tessile-pmi-uniontessile"),
        ("gender_violence", "commercio-confcommercio"),
    ],
)
def test_no_top_up_goes_with_a_direct_payment(name: str, ccnl_id: str) -> None:
    """The employer cannot top up an indemnity it does not see."""
    clause = getattr(_insured(ccnl_id), name)
    assert clause is not None

    with pytest.raises(ValidationError, match="INPS pays directly"):
        InsuredAbsenceRules.model_validate({**_insured().__dict__, name: clause})


@pytest.mark.parametrize(
    ("starts", "until"),
    [((6,), None), ((0, 0), None), ((0, 24, 6), None), ((0, 6), 180)],
    ids=["not-from-zero", "repeated", "unordered", "with-one-limit"],
)
def test_the_bands_of_the_injury_run_from_zero_up(
    starts: tuple[int, ...], until: int | None
) -> None:
    """Bands with a gap, or beside a single limit, are refused."""
    injury = _insured().injury
    assert injury is not None
    bands = tuple(
        InjuryExtraMonthBand(seniority_months_from=s, days=10) for s in starts
    )

    with pytest.raises(ValidationError, match="extra-month bands"):
        InjuryRules.model_validate({
            **injury.__dict__,
            "extra_month_bands": bands,
            "extra_months_until": until,
        })
