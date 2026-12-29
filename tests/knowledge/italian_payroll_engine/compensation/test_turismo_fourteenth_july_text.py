"""Art. 161 cc. 1-3, as replaced by the agreement of 5 July 2024, p. 46.

Signed scan sha256
a84052fc9e3063cf5379ae1e6374eaa0cbfdcd6de5abaf57513b0395805dea0b, read by
OCR: "A tutto il personale sarà corrisposta una mensilità della retribuzione
in atto al 30 giugno di ciascun anno"; "(2) La quattordicesima mensilità
dovrà essere corrisposta con la retribuzione del mese di luglio."; "(3) [...]
per intero [...] solo nel caso che abbiano prestato servizio nella stessa
azienda per i dodici mesi precedenti il 1° luglio".  Level 4, hired
1 January 2025: the minimum in force on 30 June 2026 is EUR 1,695.69 (the
tranche of 1 May 2026), so the fourteenth is EUR 1,695.69, with June as its
competence, paid on the day of the July payslip.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from tests.knowledge.italian_payroll_engine.turismo_cases import run
from tests.unit.italian_payroll_engine.builders import year_plan


@pytest.mark.census("turismo-federalberghi")
def test_the_fourteenth_is_the_pay_in_force_on_30_june() -> None:
    """Twelve months of service earn one month of the June pay."""
    result = run("fourteenth", 6)

    assert result.period_gross == Decimal("1695.69")


@pytest.mark.census("turismo-federalberghi")
def test_the_fourteenth_is_paid_with_the_july_payslip() -> None:
    """The June fourteenth on the day of the July pay."""
    payments = {
        str(p.run_id): p.payment_date
        for p in PayrollEngine.bundled().plan_payments(
            year_plan(2026, "turismo-federalberghi", "4")
        )
    }

    assert payments["2026-06-fourteenth"] == payments["2026-07-regular"]
    assert payments["2026-06-fourteenth"].month == date(2026, 7, 1).month
