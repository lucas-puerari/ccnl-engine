"""The quadri of Commercio: the trasferta of a transfer without notice.

Art. 130 (2026 text, PDF p. 168): a transfer that changes residence is
given 60 days of notice, and "Qualora il periodo di preavviso [...] non
venga rispettato in tutto od in parte, al quadro per il periodo di
preavviso residuo spetterà il trattamento di trasferta di cui all'art.
183": "una diaria non inferiore al doppio della quota giornaliera della
retribuzione di fatto", a third less "qualora non vi sia pernottamento fuori
sede".  A quadro in March 2026: 2183.09 paga base, 540.37 contingenza and
EDR, 260.76 indennità di funzione (art. 132), 2984.22 x 2 / 26 = 229.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("overnight", "daily"), [(True, "229.56"), (False, "153.04")])
def test_the_residual_notice_of_art_130_pays_the_diaria(
    overnight: bool, daily: str
) -> None:
    """The days of notice missing are paid as a mission of art. 183."""
    trip = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=20,
        outside_municipality=True,
        meals_lodging="none",
        overnight=overnight,
        tfr_base="none",
    )
    result = _run(trip, ccnl=("commercio-confcommercio", "Q"))
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")

    assert decision.inputs["daily_amount"] == Decimal(daily)
