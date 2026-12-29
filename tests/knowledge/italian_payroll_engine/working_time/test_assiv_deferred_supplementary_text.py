"""2013 art. 61, signed PDF p. 50: employer-elected deferred settlement.

Level 4 April 2026: 10 plain hours/month = 10 * 1468.88 / 173 =
EUR 84.9064. The caller's twelve-month average of EUR 84.91 enters each
whole extra month, three twelfths on a March exit = EUR 21.23 in each,
and each paid or residual ferie day at 84.91 / 26 = EUR 3.27.
The alternative immediate election pays 38% on top of the hours now.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _run(
    average: Decimal | None,
    *,
    month: int = 4,
    kind: str = "regular",
    ccnl: str = "vigilanza-privata-assiv",
    ended: bool = False,
    events: tuple[WorkEvent, ...] = (),
) -> PeriodResult:
    run = (
        PayrollRun.thirteenth(2026, month)
        if kind == "thirteenth"
        else PayrollRun.fourteenth(2026, month)
        if kind == "fourteenth"
        else PayrollRun.regular(2026, month)
    )
    return commercio_run(
        *events,
        month=month,
        run=run,
        ccnl_id=ccnl,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026 if ended else 2025, 1, 1),
            date(2026, month, 31) if ended else None,
            TerminationCause.RESIGNATION if ended else None,
        ),
        facts=PeriodFacts(supplementary_average=average),
    )


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(decision.inputs["base"]))


def test_deferred_institutes() -> None:
    """Both full extra months add 84.91; regular pay adds none."""
    for month, kind in ((12, "thirteenth"), (6, "fourteenth")):
        result = _run(Decimal("84.91"), month=month, kind=kind)
        assert amounts(result, "allowance_supplementary_average") == [Decimal("84.91")]
        assert _tfr_base(result) - _tfr_base(
            _run(Decimal(0), month=month, kind=kind)
        ) == Decimal("84.91")
    assert amounts(_run(Decimal("84.91")), "allowance_supplementary_average") == []
    assert (
        amounts(
            _run(None, month=12, kind="thirteenth"), "allowance_supplementary_average"
        )
        == []
    )


def test_termination_twelfths_and_residual_ferie() -> None:
    """March exit: 3/12 x 84.91 = 21.23 in each extra month.

    The ferie of March, 25/12 = 2.0833 days, are paid at (1,418.88 + 84.91) / 26
    = 120.50 instead of 1,418.88 / 26 = 113.69.  The TFR base holds the three
    amounts: 21.23 x 2 + 6.81 = 49.27.
    """
    result = _run(Decimal("84.91"), month=3, ended=True)
    zero = _run(Decimal(0), month=3, ended=True)
    for kind in ("thirteenth", "fourteenth"):
        assert amounts(result, f"extra_month_{kind}")[0] - amounts(
            zero, f"extra_month_{kind}"
        )[0] == Decimal("21.23")
    assert amounts(result, "leave_ferie")[0] == Decimal("120.50")
    assert amounts(zero, "leave_ferie")[0] == Decimal("113.69")
    assert _tfr_base(result) - _tfr_base(zero) == Decimal("49.27")


def test_paid_ferie_and_plain_hours_tfr() -> None:
    """One ferie day adds 3.27; two plain hours add 16.98 to TFR base."""
    ferie = LeaveTakenEvent(date(2026, 4, 8), LeaveBucket.FERIE, Decimal(1))
    result = _run(Decimal("84.91"), events=(ferie,))
    zero = _run(Decimal(0), events=(ferie,))
    assert [
        x.quantize(Decimal("0.01"))
        for x in amounts(result, "allowance_supplementary_average")
    ] == [Decimal("3.27")]
    assert _tfr_base(result) - _tfr_base(zero) == Decimal("3.27")
    hours = OvertimeEvent(
        date(2026, 4, 8),
        Decimal(2),
        kind=OvertimeKind.SUPPLEMENTARY,
        multiplier=Decimal("1.00"),
    )
    plain = _run(None, events=(hours,))
    assert _tfr_base(plain) - _tfr_base(_run(None)) == Decimal("16.98")


def test_foreign_agreement_rejects_stated_average() -> None:
    """A positive average and even an explicit zero require the art. 61 clause."""
    for value in (Decimal(0), Decimal("84.91")):
        with pytest.raises(InvalidInputError) as error:
            _run(value, ccnl="commercio-confcommercio")
        assert error.value.field == "PeriodFacts.supplementary_average"
