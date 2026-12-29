"""One bucket of leave with a fault leaves the others paid at the end.

Commercio level 5 and Sanita of the ASSISTENTI in 2026, hired in 2020 and out by
resignation on 31 May, with ten days of ferie and, in each permit bucket,
twenty hours left of 2025, plus the accrual of five months.  No clause read lets
the employer take the hours used beyond the accrual out of the other leave.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import LeaveBalance, TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_BEYOND = "leave_taken_beyond_accrual"


def _closing(ccnl: str, level: str, *overdrawn: LeaveBucket) -> PeriodResult:
    rules = load_ccnl(ccnl).work_rules
    assert rules is not None
    assert rules.leave_rules is not None
    leave = []
    for bucket in (b for b in LeaveBucket if b in rules.leave_rules.buckets):
        left = Decimal(120 if bucket.unit == "days" else 240)
        if bucket is LeaveBucket.BANCA_ORE:
            left = Decimal(12)
        taken = left + 144 if bucket in overdrawn else Decimal(0)
        leave.append(LeaveBalance(bucket, 2025, left, taken))
    return run(
        5,
        ccnl=ccnl,
        level=level,
        category=WorkerCategory.IMPIEGATO,
        hired=date(2020, 1, 1),
        ended=date(2026, 5, 31),
        ended_by=TerminationCause.RESIGNATION,
        leave=tuple(leave),
        roles=frozenset(),
    )


def _paid(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.removeprefix("leave_").removesuffix("_2026-05-regular"): i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


def _left_out(result: PeriodResult) -> list[str]:
    return [i.message.split(":")[0] for i in result.issues if i.code == _BEYOND]


@pytest.mark.parametrize(
    ("overdrawn", "paid"),
    [
        pytest.param(
            (),
            {
                "ferie": "794.86",
                "ex_festivita": "229.18",
                "rol": "262.88",
                "flessibilita": "202.22",
            },
            id="none",
        ),
        pytest.param(
            (LeaveBucket.ROL,),
            {"ferie": "794.86", "ex_festivita": "229.18", "flessibilita": "202.22"},
            id="one",
        ),
        pytest.param(
            (LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA),
            {"ferie": "794.86", "flessibilita": "202.22"},
            id="two",
        ),
    ],
)
def test_commercio_pays_the_buckets_without_a_fault(
    overdrawn: tuple[LeaveBucket, ...], paid: dict[str, str]
) -> None:
    """The ferie and the sound permits, whole; each fault named, no set-off."""
    result = _closing("commercio-confcommercio", "5", *overdrawn)
    assert _paid(result) == {k: Decimal(v) for k, v in paid.items()}
    assert sorted(_left_out(result)) == sorted(str(b) for b in overdrawn)
    (decision,) = (
        d for d in result.decisions if d.capability == "termination_residual_leave"
    )
    assert decision.amount == sum(_paid(result).values())
    blocked = [b for b in result.blockers if b.feature == decision.capability]
    assert bool(blocked) is bool(overdrawn)


def test_sanita_pays_the_ferie_beside_an_hour_in_the_bank() -> None:
    """950.68 of ferie; no clause values the hour at the end: it stays out."""
    result = _closing("sanita-aran", "ASSISTENTI")
    assert _paid(result) == {"ferie": Decimal("950.68")}
    (issue,) = (i for i in result.issues if i.code == "permit_basis_not_sourced")
    assert issue.message.startswith("banca_ore: 1.00 hours left")
