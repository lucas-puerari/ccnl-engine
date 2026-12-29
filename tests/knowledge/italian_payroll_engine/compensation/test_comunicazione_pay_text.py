"""Area comunicazione: the first six months of art. 37 and the cash handling.

Signed text of 27 February 2018, PDF pages.

- Art. 37 (p. 38): the workers hired under art. 22 of L. 56/1987 "percepiranno per
  un periodo di sei mesi un trattamento economico pari all'80% della retribuzione
  globale [...] prevista dal presente c.c.n.l. per il lavoratore inquadrato nel 5°
  livello".
- Art. 68 (p. 56): the impiegato who handles money, "responsabilità per errore anche
  finanziario", has "una particolare indennità mensile pari al 7%" of the base pay.

Level 5 in March 2026: 1,581.74, and 80% is 1,265.39; level 4, 1,808.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Apprentice, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_ENTRY = Permanent(entry_pay=True)


@pytest.mark.parametrize(
    ("hired", "contract", "pay"),
    [
        (date(2026, 3, 1), _ENTRY, "1265.39"),
        (date(2025, 10, 1), _ENTRY, "1265.39"),
        (date(2025, 9, 1), _ENTRY, "1581.74"),
        (date(2026, 3, 1), Permanent(), "1581.74"),
    ],
    ids=["first-month", "sixth-month", "seventh-month", "any-other-hire"],
)
def test_the_first_six_months(hired: date, contract: Permanent, pay: str) -> None:
    """80% of level 5, only when the employer states the hire of the clause."""
    result = artisan(level="5", hired=hired, contract_type=contract)

    assert amounts(result, "base_salary") == [Decimal(pay)]


def test_an_apprentice_has_the_share_of_the_group() -> None:
    """60% of level 5 in the first year of the third group: no entry pay."""
    apprentice = Apprentice(months_elapsed=0, track="artigiane_gruppo_3")
    result = artisan(level="5", hired=date(2026, 3, 1), contract_type=apprentice)

    assert amounts(result, "base_salary") == [Decimal("949.04")]


@pytest.mark.parametrize("level", ["6", "5bis", "4", "3", "2"])
def test_the_clause_names_level_five_alone(level: str) -> None:
    """The run stops: the pay of the clause is that of the 5th level."""
    with pytest.raises(InvalidInputError, match=f"excludes level {level}"):
        artisan(level=level, hired=date(2026, 3, 1), contract_type=_ENTRY)


@pytest.mark.parametrize(
    ("level", "roles", "paid"),
    [
        ("4", frozenset({"maneggio_denaro"}), ["126.60"]),
        ("2", frozenset({"maneggio_denaro"}), ["145.47"]),
        ("4", frozenset(), []),
    ],
    ids=["level-4", "level-2", "no-money"],
)
def test_the_cash_handling(level: str, roles: frozenset[str], paid: list[str]) -> None:
    """7% of the pay of the level, not of the increments of ten years."""
    result = artisan(
        level=level,
        hired=date(2016, 1, 1),
        category=WorkerCategory.IMPIEGATO,
        roles=roles,
    )

    assert amounts(result, "allowance_CASH") == [Decimal(a) for a in paid]
