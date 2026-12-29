"""Chimica affini PMI: the 25 euro of a firm outside ENFEA are pay of the month.

Renewal of 8 March 2019, point 11 n. 3 (PDF p. 8): a firm outside ENFEA or ENFEA
Salute, "anche ad uno solo degli Enti", owes 25.00 euro for thirteen months, "un
elemento aggiuntivo della retribuzione (E.A.R.) che incide su tutti gli istituti
retributivi di legge e contrattuali, compresi quelli indiretti o differiti, escluso il
TFR".

What the 25.00, paid once, add at level D, hired in 2024:

- ten hours of overtime: 25.00 / 175 x 10 = 1.43.  The premium is on the elements 1), 2)
  and 3) of art. 25 A alone (art. 17, text of 2009, p. 140);
- a month of sickness, 25.00 less in the pay and 25.00 more in the treatment;
- the tredicesima, 25.00;
- the end on 30 June: notice of 15 of 26 days with its twelfth, 25.00 x 13 / 12 x
  15 / 26 = 15.62; six twelfths of the 13th, 12.50; the 1.67 days of ferie matured in
  June, 25.00 / 23.33333333 x 1.666667 = 1.79.

The TFR base is the same in all of them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    OvertimeEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_run = partial(run, ccnl="chimica-affini-pmi-unionchimica", level="D")
_BOTH = frozenset({"enfea", "enfea_salute"})
_END = date(2026, 6, 30)
_MONTH = "allowance_enfea_element_2026-"
_ILL = SicknessEpisode(
    "ill",
    date(2026, 3, 2),
    date(2026, 3, 31),
    hospital_stays=(),
    serious_illness=False,
    excluded_comporto_days=(),
)


def _overtime(funds: frozenset[str]) -> PeriodResult:
    return _run(3, OvertimeEvent(date(2026, 3, 10), Decimal(10)), funds=funds)


def _sickness(funds: frozenset[str]) -> PeriodResult:
    return _run(3, _ILL, funds=funds)


def _thirteenth(funds: frozenset[str]) -> PeriodResult:
    return _run(12, thirteenth=True, funds=funds)


def _the_end(funds: frozenset[str]) -> PeriodResult:
    return _run(6, NoticeIndemnityEvent(_END), ended=_END, funds=funds)


def _tfr(result: PeriodResult) -> object:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


@pytest.mark.parametrize(
    "paid", [frozenset(), frozenset({"enfea"}), frozenset({"enfea_salute"})]
)
@pytest.mark.parametrize(
    ("case", "added"),
    [
        pytest.param(
            _overtime,
            {_MONTH + "03-regular": "25.00", "2026-03-regular_evt0": "1.43"},
            id="overtime",
        ),
        pytest.param(
            _sickness,
            {_MONTH + "03-regular": "25.00", "2026-03-regular_evt0_abs": "25.00"},
            id="sickness",
        ),
        pytest.param(_thirteenth, {_MONTH + "12-thirteenth": "25.00"}, id="thirteenth"),
        pytest.param(
            _the_end,
            {
                _MONTH + "06-regular": "25.00",
                "2026-06-regular_evt0": "15.62",
                "extra_month_thirteenth_2026-06-regular": "12.50",
                "leave_ferie_2026-06-regular": "1.79",
            },
            id="end",
        ),
    ],
)
def test_the_element_is_in_every_institute(
    paid: frozenset[str],
    case: Callable[[frozenset[str]], PeriodResult],
    added: dict[str, str],
) -> None:
    """25.00 once, whichever fund is left out, and nothing in the TFR."""
    outside, inside = case(paid), case(_BOTH)
    before = {i.item_id: i.amount for i in inside.pay_items}
    after = {i.item_id: i.amount for i in outside.pay_items}

    assert {k: str(after[k] - before.get(k, Decimal(0))) for k in added} == added
    assert not [k for k in before if "enfea_element" in k]
    assert _tfr(outside) == _tfr(inside)


def test_the_sick_worker_loses_nothing_of_it() -> None:
    """INPS and the firm give the 25.00 of the days away."""
    outside, inside = _sickness(frozenset()), _sickness(_BOTH)
    treatment = [
        sum(
            i.amount
            for i in result.pay_items
            if i.item_id.startswith("2026-03-regular_evt0")
            and not i.item_id.endswith("_abs")
        )
        for result in (outside, inside)
    ]

    assert treatment[0] - treatment[1] == Decimal("25.00")


def test_an_apprentice_has_it_whole() -> None:
    """The line that cut it for the apprentices is struck through (2019, p. 8)."""
    result = _run(
        3,
        funds=frozenset(),
        hired=date(2025, 10, 1),
        apprentice=Apprentice(
            5, "professionalizzante_C_H", training_ends_on=date(2028, 9, 30)
        ),
    )

    assert paid(result, _MONTH + "03-regular") == Decimal("25.00")
