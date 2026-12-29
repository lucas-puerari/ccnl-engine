"""Pubblici esercizi FIPE art. 200, the top-up of the maternity leave (2018 text).

"per un periodo di cinque mesi, ad un'integrazione dell'indennità a carico
dell'INPS, da corrispondersi dal datore di lavoro, a proprio carico, in
modo da raggiungere complessivamente la misura del cento per cento della
retribuzione giornaliera netta": 100% of the net daily pay for the five
months of the compulsory leave.

Level 4 operaia, 1,692.69 a month, leave from 1 July to 10 December 2026.
The month before the leave paid 1,300.00 over 26 days: 50.00 a day, and 8.6667 of the
two extra months (1,300.00 / 12 x 2 / 25), 58.6667.  November: INPS pays
58.6667 x 80% x 30 = 1,408.00, 1,560.23 before the worker's 9.7567%.  The
top-up is 1,692.69 - 1,560.23 = 132.46.  The five months end on 30 November:
150 days ended on the 27th and paid 119.22.  In December the INPS indemnity
alone.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import InpsSicknessBase, MaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_FIPE = "pubblici-esercizi-fipe-angem"
_LEAVE = MaternityLeaveEvent(
    date(2026, 7, 1),
    date(2026, 12, 10),
    maternity_base_pay=InpsSicknessBase(Decimal("1300.00"), Decimal(0), paid_days=26),
)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_top_up_of_art_200() -> None:
    """To 100% of the net daily pay for five months."""
    work = load_ccnl(_FIPE).work_rules
    assert work is not None
    assert work.insured_absence is not None
    maternity = work.insured_absence.maternity
    assert maternity is not None

    assert (
        maternity.integration_rate,
        maternity.net_basis,
        maternity.integration_months,
    ) == (Decimal(1), True, 5)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("month", "top_up"),
    [(11, [Decimal("132.46")]), (12, [])],
    ids=["fifth-month", "past-it"],
)
def test_the_fifth_month_is_topped_up_whole(month: int, top_up: list[Decimal]) -> None:
    """November to its last day, nothing in December."""
    result = run(
        "regular",
        month,
        ccnl=_FIPE,
        events=(_LEAVE,),
        employment={"category": WorkerCategory.OPERAIO},
        employer={"contractual_funds": frozenset({"ebt", "fondo_est"})},
    )

    paid = [i.amount for i in result.pay_items if i.kind == "absence_integration_item"]
    assert paid == top_up
