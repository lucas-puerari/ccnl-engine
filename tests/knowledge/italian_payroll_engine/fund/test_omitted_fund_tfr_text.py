"""The element of an omitted fund out of the TFR, to the last run.

"Un elemento aggiuntivo della retribuzione (E.A.R.) che incide su tutti gli
istituti retributivi di legge e contrattuali, compresi quelli indiretti o
differiti, escluso il TFR": Metalmeccanico Confapi (2017, p. 131), Logistica,
artisan section (p. 104), Area Meccanica artigianato (art. 11 n. 4, PDF p. 37) and
Pulizia artigianato (art. 7 punto 4, 2014, p. 5).

The leave left and the notice are paid with the element in them.  Where these
agreements count the two indemnities in the TFR, the part of the element stays
out: the accrual moves by the INPS 0.50% on what the element adds, and by
nothing else.  End on 31 March 2026, hired on 1 January 2020:

- Confapi, level 4: 25.00 + 6.25 of the 13th + 3.18 of leave = 34.43, 0.17; a notice
  of two months at 25.00 x 13/12, 54.17 more: 88.60, 0.44.
- Logistica, level 3: 30.00 + 7.50 + 3.80 = 41.30, 0.21; a notice of a month and a
  half at 32.50, 48.75 more: 90.05, 0.45.
- Area Meccanica, level 4: 30.00 + 7.50 + 17.33 hours of ferie and permits of March,
  3.00 = 40.50, 0.20; a notice of a month and a half, 48.75 more: 89.25, 0.45.

Confapi, art. 24 (p. 95), pays the eight hours of the steel shifts with the
thirteenth, at its value: 8 x 25.00 / 173 = 1.16 beside the 25.00 of the 13th, and
the base of the TFR does not move.  Nor with a holiday on a Sunday, 1 November 2026,
and with 4 November where the clause pays it so:

- Confapi, 1/26 of the month: 25.00 / 26 = 0.96 a day, two days 1.92.
- Logistica, 1/22: 30.00 / 22 = 1.36, one day.
- Area Meccanica, operai, a sixth of 40 hours at 1/173: 30.00 x 6.6667 / 173 = 1.16
  a day, two days 2.31.

The premium of regular work holds the element, and its TFR does not: eight hours of
a holiday paid 155% at Confapi, 8 x 1.55 x 25.00 / 173 = 1.79; eight supplementary
hours of Pulizia artigianato, whose premium is on the minimo alone, 8 x 30.00 / 173 =
1.39.  Art. 26 counts those hours in the TFR: ours is that the element in them stays
out, by the words of its own clause.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census(
    "metalmeccanico-confapi",
    "logistica-trasporto-confetra",
    "metalmeccanico-artigianato",
    "pulizia-artigianato-confartigianato",
)

_CONFAPI = "metalmeccanico-confapi"
_LOGISTICA = "logistica-trasporto-confetra"
_MECCANICA = "metalmeccanico-artigianato"
_PULIZIA = "pulizia-artigianato-confartigianato"
_FUNDS = {
    _CONFAPI: {"ebm"},
    _LOGISTICA: {"ebna", "sanarti"},
    _MECCANICA: {"ebna", "sanarti"},
    _PULIZIA: {"ebna", "sanarti"},
}
_END = date(2026, 3, 31)
_ENDED = EmploymentPeriod(
    date(2020, 1, 1),
    _END,
    ended_by=TerminationCause.DISMISSAL,
    just_cause=False,
)


_SECTORS = {_LOGISTICA: "artigianato", _MECCANICA: "metalmeccanica"}


def _run(ccnl_id: str, omitted: str, *, notice: bool) -> PeriodResult:
    return commercio_run(
        *((NoticeIndemnityEvent(_END),) if notice else ()),
        ccnl_id=ccnl_id,
        level_code="3" if ccnl_id == _LOGISTICA else "4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=_ENDED,
        employer=EmployerProfile(
            headcount=Headcount(20),
            contractual_funds=frozenset(_FUNDS[ccnl_id] - {omitted}),
            patron_saint_day="06-24",
            subsector=_SECTORS.get(ccnl_id),
        ),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "notice", "more", "less"),
    [
        (_CONFAPI, "ebm", False, "34.43", "0.17"),
        (_CONFAPI, "ebm", True, "88.60", "0.44"),
        (_LOGISTICA, "ebna", False, "41.30", "0.21"),
        (_LOGISTICA, "ebna", True, "90.05", "0.45"),
        (_MECCANICA, "ebna", False, "40.50", "0.20"),
        (_MECCANICA, "ebna", True, "89.25", "0.45"),
    ],
)
def test_the_indemnities_of_the_end_leave_it_out_of_the_tfr(
    ccnl_id: str, omitted: str, *, notice: bool, more: str, less: str
) -> None:
    """The gross rises by the element; the TFR falls by the 0.50% of it, a cent off."""
    outside = _run(ccnl_id, omitted, notice=notice)
    inside = _run(ccnl_id, "", notice=notice)

    def tfr(result: PeriodResult) -> Decimal:
        (item,) = (i for i in result.pay_items if i.item_id.startswith("tfr_"))
        return item.amount

    assert outside.period_gross - inside.period_gross == Decimal(more)
    assert abs(tfr(inside) - tfr(outside) - Decimal(less)) <= Decimal("0.01")


def _tfr_base(result: PeriodResult) -> Decimal:
    (found,) = (d for d in result.decisions if d.reason_code == "accrued")
    return Decimal(found.inputs["base"])


_HOLIDAY = HolidayWorkEvent(date(2026, 6, 2), hours=Decimal(8), regular=True)
_SUPPLEMENTARY = OvertimeEvent(
    date(2026, 6, 9), Decimal(8), kind=OvertimeKind.SUPPLEMENTARY
)


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "event", "more"),
    [
        (_CONFAPI, "ebm", _HOLIDAY, "26.79"),
        (_PULIZIA, "ebna", _SUPPLEMENTARY, "31.39"),
    ],
    ids=["confapi-holiday", "pulizia-supplementary"],
)
def test_the_premium_leaves_it_out_of_the_tfr(
    ccnl_id: str, omitted: str, event: HolidayWorkEvent | OvertimeEvent, more: str
) -> None:
    """The month and the hours more, a cent off; none of it in the TFR base."""

    def june(funds: set[str]) -> PeriodResult:
        return commercio_run(
            event,
            month=6,
            ccnl_id=ccnl_id,
            level_code="5" if ccnl_id == _PULIZIA else "4",
            category=WorkerCategory.OPERAIO,
            employer=EmployerProfile(
                headcount=Headcount(20), contractual_funds=frozenset(funds)
            ),
        )

    outside, inside = june(_FUNDS[ccnl_id] - {omitted}), june(_FUNDS[ccnl_id])
    added = outside.period_gross - inside.period_gross

    assert abs(added - Decimal(more)) <= Decimal("0.01")
    assert abs(_tfr_base(outside) - _tfr_base(inside)) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "more"),
    [
        (_CONFAPI, "ebm", "26.92"),
        (_LOGISTICA, "ebna", "31.36"),
        (_MECCANICA, "ebna", "32.31"),
    ],
)
def test_a_holiday_on_a_sunday_leaves_it_out_of_the_tfr(
    ccnl_id: str, omitted: str, more: str
) -> None:
    """The month and the day more, a cent off; none of it in the TFR base."""

    def november(funds: set[str]) -> PeriodResult:
        return commercio_run(
            month=11,
            ccnl_id=ccnl_id,
            level_code="3" if ccnl_id == _LOGISTICA else "4",
            category=WorkerCategory.OPERAIO,
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=frozenset(funds),
                patron_saint_day="06-24",
                subsector=_SECTORS.get(ccnl_id),
            ),
        )

    outside = november(_FUNDS[ccnl_id] - {omitted})
    inside = november(_FUNDS[ccnl_id])
    added = outside.period_gross - inside.period_gross

    assert abs(added - Decimal(more)) <= Decimal("0.01")
    assert abs(_tfr_base(outside) - _tfr_base(inside)) <= Decimal("0.01")


def test_the_hours_of_the_steel_shifts_leave_it_out_of_the_tfr() -> None:
    """26.16 more with the thirteenth, none of it in the TFR base."""

    def december(*funds: str) -> PeriodResult:
        return commercio_run(
            run=PayrollRun.thirteenth(2026, 12),
            month=12,
            ccnl_id=_CONFAPI,
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            qualifying_shifts=True,
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=frozenset(funds),
                subsector="steel",
            ),
        )

    outside, inside = december(), december("ebm")

    assert outside.period_gross - inside.period_gross == Decimal("26.16")
    assert _tfr_base(outside) == _tfr_base(inside)
