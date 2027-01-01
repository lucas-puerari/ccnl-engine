"""Hand oracle: the Logistica 6J apprentice and its promotion to level 6.

Testo unico of 25 September 2025, art. 6: the 6J workers "se apprendisti
saranno inquadrati al 6° livello dopo 24 mesi"; the level ends on
31 December 2025.  Art. 57 Table A: 6° Junior 75% and 85%; "Dopo un biennio
di apprendistato al 6° livello Junior il lavoratore prosegue l'apprendistato
per un ulteriore anno al 6° livello" (6°: 75%, 85%, 100%).  The EDR of 2021
is not scaled (6J 7.58, 6 8.26), nor is the EPA (6J none in 2025, 6 23.33):
art. 57 c. 8 scales "il minimo contrattuale" alone (maintainer decision of
2026-12-19).

- June 2025, month 5: 1,464.53 x 75% = 1,098.3975 = 1,098.40;
- June 2025, month 15: 1,464.53 x 85% = 1,244.8505 = 1,244.85;
- November 2025, month 25: level 6, 100% of the minimo 1,592.38, + EPA 23.33;
- January 2026, month 5: level 6 by the cutoff, 1,625.41 x 75% =
  1,219.0575 = 1,219.06, + EPA 23.33 + 8.26 = 1,250.65 gross.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice


def test_the_cutoff_keeps_the_apprenticeship_year() -> None:
    """January 2026, month 5: 1,625.41 x 75% = 1,219.06 + 23.33 + 8.26 = 1,250.65."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 25),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                roles=frozenset(),
                level_code="6J",
                contract_type=Apprentice(months_elapsed=5, track="standard"),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="F205"),
        )
    )
    assert result.period_gross == Decimal("1250.65")
