"""Federmeccanica 22 November 2025: the sickness of a fixed-term contract.

Sez. Quarta Titolo I art. 4 A (p. 47): "Per i contratti con durata fino a 24
mesi, nell'ambito della durata dei contratti medesimi, i periodi di
conservazione del posto e di trattamento economico previsti dall'articolo 2,
Sezione Quarta - Titolo VI per i lavoratori con anzianità di servizio fino a 3
anni compiuti si applicano secondo il principio di proporzionalità diretta."
Those periods (pp. 158-160) are 183 days of comporto, 274 of the comporto
prolungato and 122 of whole pay, then 80%.

An impiegato C3, 2,211.43 a month, 2,211.43 / 26 = 85.0550 a day, no INPS
indemnity.

The clause does not say what the proportion is measured on: over 24, the
longest contract in proportion, the reading more favourable to the worker.

Six months of contract: whole pay 122 x 6 / 24 = 30.5, 31 days; comporto
prolungato of one illness 274 x 6 / 24 = 68.5, 69 days.  Sick from 11 May
2026, the 31 days end on 10 June: June has 9 working days whole and 17 at
80%, 9 x 85.0550 + 17 x 85.0550 x 0.80 = 1,922.24.  Sick from 13 April, the 31
days end on 13 May and the 69 on 20 June: 18 working days at 80%, 1,224.79.

Sick from 2 March, 30 June is the 121st day.  With 12 months the whole pay
lasts 61 days, to 1 May, and June is at 80%: 1,769.14; with 24 months the 122
days are whole and June is 2,211.43, as with 25.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import FixedTerm, NaspiExclusion
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
    run,
)

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_LAST = date(2026, 6, 30)
_ASKED = "sickness_contract_months_unknown"
_BEYOND = "sickness_beyond_comporto"


def _sick(
    first: date, months: int | None, last: date = _LAST
) -> tuple[Decimal, set[str]]:
    result = run(
        6,
        SicknessEpisode("S1", first, last),
        category=IMPIEGATO,
        hired=date(2026, 1, 1),
        fixed_term=FixedTerm(
            renewals=0, naspi_exclusion=NaspiExclusion.NONE, planned_months=months
        ),
    )
    return paid(result, "_intg"), {issue.code for issue in result.issues}


def test_six_months_of_contract() -> None:
    """31 days whole, then 80% to the 69th day."""
    amount, codes = _sick(date(2026, 5, 11), 6)
    assert amount == Decimal("1922.24")
    assert not codes & {_ASKED, _BEYOND, "sickness_fixed_term_proportion"}
    amount, codes = _sick(date(2026, 4, 13), 6)
    assert amount == Decimal("1224.79")
    assert _BEYOND in codes


def test_twelve_months_of_contract() -> None:
    """61 days whole, half of those of a permanent contract."""
    assert _sick(date(2026, 3, 2), 12)[0] == Decimal("1769.14")


def test_from_24_months_the_days_are_whole() -> None:
    """24 months are the longest contract in proportion, and its whole."""
    assert _sick(date(2026, 3, 2), 24)[0] == Decimal("2211.43")
    assert _sick(date(2026, 3, 2), 25)[0] == Decimal("2211.43")


def test_the_length_is_asked() -> None:
    """One month has 122 / 24 = 5.08, six days of whole pay: past them only."""
    amount, codes = _sick(date(2026, 5, 11), None)
    assert amount == Decimal("2211.43")
    assert _ASKED in codes
    assert _ASKED in _sick(date(2026, 6, 24), None)[1]
    assert _ASKED not in _sick(date(2026, 6, 24), None, date(2026, 6, 29))[1]
