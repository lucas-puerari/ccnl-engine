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
- Area Meccanica, level 4: 30.00 + 7.50 = 37.50, 0.19; a notice of a month and a half,
  48.75 more: 86.25, 0.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.events import NoticeIndemnityEvent
from ccnl_engine.inputs import EmploymentPeriod
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census(
    "metalmeccanico-confapi",
    "logistica-trasporto-confetra",
    "metalmeccanico-artigianato",
)

_CONFAPI = "metalmeccanico-confapi"
_LOGISTICA = "logistica-trasporto-confetra"
_MECCANICA = "metalmeccanico-artigianato"
_FUNDS = {
    _CONFAPI: {"ebm"},
    _LOGISTICA: {"ebna", "sanarti"},
    _MECCANICA: {"ebna", "sanarti"},
}
_END = date(2026, 3, 31)
_ENDED = EmploymentPeriod(
    date(2020, 1, 1),
    _END,
    ended_by=TerminationCause.DISMISSAL,
    just_cause=False,
)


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
            subsector="artigianato" if ccnl_id == _LOGISTICA else None,
        ),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "omitted", "notice", "more", "less"),
    [
        (_CONFAPI, "ebm", False, "34.43", "0.17"),
        (_CONFAPI, "ebm", True, "88.60", "0.44"),
        (_LOGISTICA, "ebna", False, "41.30", "0.21"),
        (_LOGISTICA, "ebna", True, "90.05", "0.45"),
        (_MECCANICA, "ebna", False, "37.50", "0.19"),
        (_MECCANICA, "ebna", True, "86.25", "0.43"),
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
