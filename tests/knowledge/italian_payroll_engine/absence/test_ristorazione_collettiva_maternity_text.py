"""Ristorazione collettiva: the maternity top-up of art. 200.

Renewal of 5 June 2024, p. 21: "Durante il congedo di maternità (astensione
obbligatoria) la lavoratrice ha diritto, per un periodo di cinque mesi, ad
un'integrazione dell'indennità a carico dell'INPS, da corrispondersi dal datore
di lavoro, a proprio carico, in modo da raggiungere complessivamente la misura
del cento per cento della retribuzione giornaliera netta".

Level 4 on leave from 1 July 2026: 1,692.69 a month from September, the same
pay as in the Pubblici esercizi file, on an INPS base of 1,300.00 without
ratei.  November is topped up by 132.46 and December, past the five months, by
nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import InpsSicknessBase, MaternityLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_LEAVE = MaternityLeaveEvent(
    date(2026, 7, 1),
    date(2026, 12, 10),
    maternity_base_pay=InpsSicknessBase(Decimal("1300.00"), Decimal(0), paid_days=26),
)


@pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")
@pytest.mark.parametrize(
    ("month", "top_up"),
    [(11, [Decimal("132.46")]), (12, [])],
    ids=["fifth-month", "past-it"],
)
def test_the_five_months_are_topped_up(month: int, top_up: list[Decimal]) -> None:
    """To the whole net pay until the end of November."""
    result = run(
        "regular",
        month,
        ccnl=CATERING,
        events=(_LEAVE,),
        employment={"category": WorkerCategory.OPERAIO},
        employer={"contractual_funds": frozenset({"ebt", "fondo_est"})},
    )
    paid = [i.amount for i in result.pay_items if i.kind == "absence_integration_item"]
    assert paid == top_up
