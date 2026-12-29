"""Pubblici esercizi FIPE arts. 191 and 193, the work injury (2018 text).

Art. 191 c. 3: "l'intera retribuzione per la giornata in cui avviene
l'infortunio ed una indennità pari al sessanta per cento della normale
retribuzione giornaliera per i tre giorni successivi (periodo di
carenza)"; c. 4: "una integrazione dell'indennità corrisposta dall'INAIL
fino a raggiungere il cento per cento della retribuzione".  Art. 193: the
INAIL indemnity advanced to the workers with an open-ended contract.

The article is in the general part: collective catering has no other rule.
INAIL includes the 13th and 14th months, so its daily base is multiplied by
14 / 12 without rounding before the indemnity of the run.
Level 4 in September 2026, 1,692.69, hurt on Monday 7 and absent to Friday 18:

- ten payable days taken off, 1,692.69 x 10 / 26 = 651.03;
- 8, 9 and 10 September, 0.60 x 1,692.69 x 3 / 26 = 0.60 x 195.31 = 117.19;
- INAIL for the eight days from the 11th, 0.60 of 1,692.69 / 172 x 40 / 6 =
  45.9257 a day after the 60% rate and 14 / 12 factor, 367.41 in all;
- the employer brings the seven payable days of them to 100%:
  651.03 - 195.31 = 455.72, less 367.41 = 88.31.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.fipe_cases import (
    CATERING,
    MAIN,
    amount,
    run,
)

_WORK = load_ccnl("pubblici-esercizi-fipe-angem").work_rules


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_injury_of_arts_191_and_193() -> None:
    """60% for the carenza, the INAIL indemnity topped up to 100%."""
    assert _WORK is not None
    assert _WORK.insured_absence is not None
    injury = _WORK.insured_absence.injury
    assert injury is not None

    assert (
        injury.carenza_rate,
        injury.integration_rate,
        injury.advanced,
        injury.advanced_permanent_only,
    ) == (Decimal("0.60"), Decimal(1), True, True)


@pytest.mark.parametrize("ccnl", [MAIN, CATERING])
def test_an_injury_of_ten_payable_days(ccnl: str) -> None:
    """The carenza at 60%, the days INAIL pays brought to 100%."""
    injury = WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 18))
    operaio = {"category": WorkerCategory.OPERAIO}
    result = run(9, ccnl=ccnl, events=(injury,), employment=operaio)

    parts = [amount(result, part) for part in ("_abs", "_crnz", "_inail", "_intg")]
    assert parts == [
        Decimal("651.03"),
        Decimal("117.19"),
        Decimal("367.41"),
        Decimal("88.31"),
    ]
