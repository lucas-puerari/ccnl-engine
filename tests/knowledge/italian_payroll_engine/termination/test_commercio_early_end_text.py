"""Commercio Confcommercio art. 256: the employer ends a resignation notice early.

Last paragraph (PDF p. 249): "Su richiesta del dimissionario, il datore di
lavoro può rinunciare al preavviso, facendo in tal caso cessare subito il
rapporto di lavoro. Ove invece il datore di lavoro intenda di sua iniziativa
far cessare il rapporto prima della scadenza del preavviso, ne avrà facoltà, ma
dovrà corrispondere al lavoratore l'indennità sostitutiva nelle misure di cui
al comma precedente per il periodo di anticipata risoluzione".

By hand, level 4 hired on 1 January 2024: 1,257.46 + 524.22 = 1,781.68 a month,
with the ratei of the 13th and the 14th x 14 / 12 = 2,078.63.  Fifteen days
from 16 March on an act of 10 March, the last day of work the 26th: four days,
2,078.6267 x 4 / 30 = 277.15.  It is in the INPS base and not in the TFR base,
so the quota loses only the 0.50% of L. 297/1982 on it: 1.3858, or 1.39 between
the two quotas, each rounded to the cent (230.61 and 229.22).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)

_WORKER = Leaver("commercio-confcommercio", "4", date(2024, 1, 1))
_ACT = date(2026, 3, 10)


@pytest.mark.census("commercio-confcommercio")
def test_the_employer_pays_the_days_it_took_off() -> None:
    """277.15 to the worker, in no TFR base, and no debt of the worker."""
    left = date(2026, 3, 26)
    owed = terminate(
        _WORKER, _ACT, TerminationCause.RESIGNATION, ended=left, early_end=True
    )
    debt = terminate(_WORKER, _ACT, TerminationCause.RESIGNATION, ended=left)

    assert decision(owed, "notice_indemnity_due").amount == Decimal("277.15")
    assert "withheld_from_worker" not in {b.detail for b in owed.blockers}
    assert decision(debt, "notice_withheld_from_worker").amount == Decimal("277.15")
    assert owed.period_gross - debt.period_gross == Decimal("277.15")
    assert tfr_quota(debt) - tfr_quota(owed) == Decimal("1.39")


@pytest.mark.census("commercio-confcommercio")
def test_a_notice_worked_to_its_end_leaves_nothing() -> None:
    """Out on 30 March, the last of the fifteen days."""
    owed = terminate(
        _WORKER,
        _ACT,
        TerminationCause.RESIGNATION,
        ended=date(2026, 3, 30),
        early_end=True,
    )

    assert decision(owed, "notice_worked").amount == 0
