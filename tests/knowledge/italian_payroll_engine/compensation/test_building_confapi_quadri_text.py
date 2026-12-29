"""Edilizia Confapi Aniem, art. 76: the function allowance of the quadri.

"A decorrere dal 1° giugno 2008 l'indennità di funzione è stabilita in un
importo pari a 140 euro mensili.  Tale indennità è utile ai fini degli artt.
52, 53, 57, 62, 63, 64, 65, 66, 67, 68, 71, 72 e 99": the 13th month (63), the
premio annuo (64), sickness (66) and the TFR (72) among them.

Level 7 is 2,175.96 + 535.12 + 10.33 = 2,721.41, also for the impiegati di 1a
super, who have no allowance.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import SicknessEpisode
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-pmi-confapi-aniem")

_CLERK = "edilizia-pmi-confapi-aniem 7 impiegato"
_QUADRO = "edilizia-pmi-confapi-aniem 7 quadro quadro"


def test_a_quadro_has_140_more_than_a_clerk_of_the_same_level() -> None:
    """The month: 2,721.41 and 2,861.41."""
    assert building_payslip(_CLERK, 5).period_gross == Decimal("2721.41")
    assert building_payslip(_QUADRO, 5).period_gross == Decimal("2861.41")


@pytest.mark.parametrize(
    "run",
    [
        pytest.param(PayrollRun.thirteenth(2026, 12), id="tredicesima"),
        pytest.param(PayrollRun.fourteenth(2026, 6), id="premio-annuo"),
    ],
)
def test_the_extra_months_have_it(run: PayrollRun) -> None:
    """Arts. 63 and 64."""
    assert building_payslip(_QUADRO, run.month, run=run).period_gross == Decimal(
        "2861.41"
    )


def test_a_month_of_sickness_has_it() -> None:
    """Art. 66: the whole pay for the first six months."""
    whole = SicknessEpisode("may", date(2026, 5, 1), date(2026, 5, 31))
    result = building_payslip(_QUADRO, 5, events=(whole,))

    assert result.period_gross - result.unpaid_absence_deduction == Decimal("2861.41")


def test_the_tfr_has_it() -> None:
    """Art. 72: 2,851.08 / 13.5 less the 0.50% are 196.88, 187.21 without."""
    amounts = [
        d.amount
        for worker in (_CLERK, _QUADRO)
        for d in building_payslip(worker, 5).decisions
        if d.capability == "tfr"
    ]

    assert amounts == [Decimal("187.21"), Decimal("196.88")]
