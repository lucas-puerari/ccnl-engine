"""DMO arts. 18, 19, 20 and 233: the element of an omitted fund, and the TFR.

Testo Unico of 29 September 2025.  The element of an employer that does not pay
"rientra nella retribuzione di fatto" of art. 191: 0.30% of paga base and
contingenza for E.Bi.Di.M. (art. 18, PDF p. 15), 16.00 for the Fondo EST (art.
19 c. 7, p. 16) and 37.00 for the Cassa QuAS (art. 20 c. 7, p. 16), 14 months.

Level IV hired in 2018, dismissed on 31 March 2026: 1,257.46 + 524.22 =
1,781.68, and 1,781.68 x 0.30% = 5.35.  The 16.00 in the notice of 30 days are
16 x 14 / 12 = 18.67; 3/12 of the 13th, 4.00; 9/12 of the 14th, 12.00.

Art. 233 c. 3 (p. 64) leaves out of the TFR base "I compensi per lavoro
straordinario e per lavoro festivo" and "L'indennità sostitutiva di ferie di
cui all'art. 142": the base of a month with ferie paid at the end is the one
without them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PeriodResult
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_END = date(2026, 3, 31)
_ENDED = EmploymentPeriod(
    date(2018, 1, 1), _END, ended_by=TerminationCause.DISMISSAL, just_cause=False
)
_NOTICE = NoticeIndemnityEvent(_END)
_FUNDS = frozenset({"ebidim", "fondo_est", "quas"})


def _run(
    omitted: str,
    *events: WorkEvent,
    level: str = "IV",
    period: EmploymentPeriod | None = None,
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="dmo-federdistribuzione",
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=_FUNDS - {omitted}
        ),
        level_code=level,
        employment_period=period or EmploymentPeriod(date(2020, 1, 1), None),
    )


def _paid(result: PeriodResult, code: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if code in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("fund", "level", "amount"),
    [("ebidim", "IV", "5.35"), ("fondo_est", "OV1", "16.00"), ("quas", "Q", "37.00")],
    ids=["ebidim", "fondo-est-of-a-seller", "quas"],
)
def test_the_element_is_paid_as_pay_of_the_month(
    fund: str, level: str, amount: str
) -> None:
    """Paid once, on an allowance line."""
    result = _run(fund, level=level)

    assert _paid(result, f"allowance_{fund}_element") == Decimal(amount)


def test_the_end_of_the_employment_holds_it() -> None:
    """The notice, the ratei and the leave left grow with it."""
    paid = _run("fondo_est", _NOTICE, period=_ENDED)
    whole = _run("none", _NOTICE, period=_ENDED)

    for line, more in (
        ("_evt0", "18.67"),
        ("extra_month_thirteenth", "4.00"),
        ("extra_month_fourteenth", "12.00"),
    ):
        assert _paid(paid, line) - _paid(whole, line) == Decimal(more)
    assert _paid(paid, "leave_") > _paid(whole, "leave_")


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    return Decimal(str(decision.inputs["base"]))


def test_the_tfr_base_leaves_out_the_ferie_paid() -> None:
    """The month and the ratei and the permits: not the ferie nor the notice."""
    ended = _run("none", _NOTICE, period=_ENDED)
    held = sum(
        _paid(ended, line)
        for line in (
            "base_salary",
            "seniority",
            "allowance_CONTINGENZA",
            "extra_month",
            "leave_rol",
            "leave_ex_festivita",
        )
    )

    assert _paid(ended, "leave_ferie") > 0
    assert _tfr_base(ended) == held


def test_the_tfr_base_leaves_out_the_overtime() -> None:
    """Two hours of weekday overtime do not move it."""
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=OvertimeKind.WEEKDAY)

    assert _tfr_base(_run("none", overtime)) == _tfr_base(_run("none"))
