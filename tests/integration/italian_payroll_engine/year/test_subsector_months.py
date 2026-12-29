"""The extra months of a sub-sector: Chimica, Lubrificanti e GPL.

CNEL 579 (testo definitivo 10 maggio 2006), Capitolo XIV, art. 21: "una
tredicesima mensilità ed alla fine del mese di giugno una quattordicesima
mensilità", the quattordicesima "riferita al periodo dal 1° luglio al 30
giugno".  The rest of the Chimica pays thirteen months.  Level D of the
Lubrificanti table, hired 1 January 2026: the June quattordicesima is six
twelfths of the June pay, 2,425.00 x 6 / 12 = 1,212.50; in a GPL firm without
a premio di partecipazione the elemento perequativo of 27.00 (text of 2018, art.
50, PDF p. 133) is in the monthly pay, (2,425.00 + 27.00) x 6 / 12 = 1,226.00.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_ENGINE = PayrollEngine.bundled()


@pytest.mark.parametrize(
    ("subsector", "fourteenth"), [("lubrificanti", True), (None, False)]
)
def test_the_lubrificanti_pay_a_fourteenth_at_the_end_of_june(
    subsector: str | None, fourteenth: bool
) -> None:
    """Lubrificanti e GPL: a June quattordicesima beside the tredicesima."""
    employment = replace(
        commercio_l4(), ccnl_id="chimica-farmaceutica-federchimica", level_code="D"
    )
    plan = year(employment)
    plan = replace(plan, employer=replace(plan.employer, subsector=subsector))

    runs = {str(p.run_id) for p in _ENGINE.plan_payments(plan)}

    assert ("2026-06-fourteenth" in runs) is fourteenth
    assert "2026-12-thirteenth" in runs


@pytest.mark.parametrize(
    ("sector", "amount"), [("lubricants", "1212.50"), ("gpl", "1226.00")]
)
def test_the_lubrificanti_fourteenth_is_six_twelfths_of_june(
    sector: str, amount: str
) -> None:
    """Hired in January: January to June of the window 1 July to 30 June."""
    employment = replace(
        commercio_l4(), ccnl_id="chimica-farmaceutica-federchimica", level_code="D"
    )
    plan = year(employment)
    employer = replace(
        plan.employer, subsector="lubrificanti", options={"oil_sector": sector}
    )
    plan = replace(plan, employer=employer)

    fourteenth = next(
        r
        for r in _ENGINE.calculate_competence_year(plan).period_results
        if r.run is not None and r.run.run_kind.value == "fourteenth"
    )
    assert fourteenth.period_gross == Decimal(amount)
