"""Commercio, operatori di vendita: the caps of the fines (2026 text).

Protocol 1 art. 22 point 3 (PDF p. 505): "multa in misura non eccedente
l'importo di mezza giornata di retribuzione"; art. 7 a) (PDF p. 495), for an
unjustified absence of up to three days: "trattenuta della retribuzione
giornaliera di fatto e multa non eccedente un importo pari al 10% (dieci per
cento) della retribuzione stessa".  Four hours of base pay stay the cap of
the law (art. 7 c. 4 L. 300/1970).

January 2026, a day of pay is a 26th of the month: OV1 1,719.11 / 26 =
66.1196, half 33.0598 -> 33.06, 10% 6.6120 -> 6.61, four hours 1,719.11 x 4 /
168 = 40.93; OV2 1,523.14 / 26 = 58.5823, half 29.29, 10% 5.86, four hours
36.27.  Each fine below is 50.00, above every cap.

Art. 15 (PDF p. 503): "per retribuzione si intende la media mensile dei guadagni
globali percepiti nei dodici mesi precedenti".  OV1 without the third element and
with 1,000.00 of average commissions: 2,717.04 / 26 = 104.5015 a day, a tenth
10.45; half, 52.25, is above the 40.88 of the law, on the base pay (art. 7 c. 4),
which is withheld.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import CommissionFacts, EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level_code", "absence", "withheld", "legal"),
    [
        ("OV1", False, "33.06", "40.93"),
        ("OV1", True, "6.61", "40.93"),
        ("OV2", False, "29.29", "36.27"),
        ("OV2", True, "5.86", "36.27"),
    ],
)
def test_the_fine_stops_at_the_cap_of_the_protocol(
    level_code: str, *, absence: bool, withheld: str, legal: str
) -> None:
    """Half a day of pay, a tenth of a day for an unjustified absence."""
    fine = DisciplinaryFineEvent(date(2026, 1, 15), Decimal(50), absence)
    plain = regular_period(level_code=level_code)
    fined = regular_period(level_code=level_code, events=(fine,))
    (decision,) = (d for d in fined.decisions if d.capability == "disciplinary_fine")

    assert decision.amount == Decimal(withheld)
    assert decision.inputs["cap"] == Decimal(legal)
    assert plain.period_net - fined.period_net == Decimal(withheld)
    assert fined.contribution_breakdown == plain.contribution_breakdown


@pytest.mark.census("commercio-confcommercio")
def test_the_other_levels_keep_the_four_hours_of_the_law() -> None:
    """Level 4, art. 242 point 3: 42.47, no share of a day of pay."""
    fine = DisciplinaryFineEvent(
        date(2026, 1, 15), Decimal(50), unjustified_absence=True
    )
    result = regular_period(events=(fine,))
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")

    assert decision.amount == Decimal("42.47")
    assert "ccnl_cap" not in decision.inputs


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("absence", "withheld", "cap"),
    [(False, "40.88", "52.25"), (True, "10.45", "10.45")],
    ids=["other", "absence"],
)
def test_the_day_of_pay_holds_the_commissions(
    *, absence: bool, withheld: str, cap: str
) -> None:
    """The average of the twelve months before is in the day of art. 15."""
    result = commercio_run(
        DisciplinaryFineEvent(date(2026, 1, 15), Decimal(50), absence),
        month=1,
        level_code="OV1",
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        facts=PeriodFacts(
            commission=CommissionFacts(twelve_month_average=Decimal(1000))
        ),
    )
    (decision,) = (d for d in result.decisions if d.capability == "disciplinary_fine")

    assert decision.amount == Decimal(withheld)
    assert decision.inputs["ccnl_cap"] == Decimal(cap)
