"""Federmeccanica 22 November 2025, Title IV art. 11 (p. 136): handling cash.

Who handles cash "con responsabilità per errore anche finanziaria" has "una
particolare indennità mensile pari al 6 per cento del minimo tabellare".  C3
from June 2026: 2,211.43 x 6% = 132.69, without the scatti.  No clause takes it
out of an institute: it is in the thirteenth, "ragguagliato alla retribuzione
globale di fatto" (art. 7, p. 135).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_CODE = "allowance_MANEGGIO_DENARO_"


def test_the_cash_handling_allowance() -> None:
    """The role has 132.69 in June and in the thirteenth, the others nothing."""
    cashier = frozenset({"maneggio_denaro"})
    month, other = run(6, roles=cashier), run(6, roles=frozenset())
    december = run(12, roles=cashier, thirteenth=True)
    assert paid(month, f"{_CODE}2026-06-regular") == Decimal("132.69")
    assert paid(december, f"{_CODE}2026-12-thirteenth") == Decimal("132.69")
    assert month.period_gross - other.period_gross == Decimal("132.69")


def test_a_run_without_the_roles_has_a_notice() -> None:
    """Nothing is paid, the role and the 132.69 are named, the run is not blocked."""
    unstated = run(6)
    (notice,) = [i for i in unstated.issues if i.code == "uncommon_role_unstated"]
    assert "role maneggio_denaro (MANEGGIO_DENARO, 132.69 a month)" in notice.message
    assert not notice.blocks
    assert paid(unstated, f"{_CODE}2026-06-regular") == Decimal(0)
    assert "roles_unknown" not in {issue.code for issue in unstated.issues}


def test_a_worker_of_no_role_has_no_notice() -> None:
    """An empty set of roles answers the question."""
    codes = {issue.code for issue in run(6, roles=frozenset()).issues}
    assert not codes & {"uncommon_role_unstated", "roles_unknown"}


def test_an_apprentice_has_the_six_per_cent_of_the_whole_minimo() -> None:
    """At 85% of the pay the allowance is still 132.69, not 112.79."""
    apprentice = Apprentice(months_elapsed=0, track="professionalizzante_36")
    cashier = run(6, roles=frozenset({"maneggio_denaro"}), apprentice=apprentice)
    assert paid(cashier, f"{_CODE}2026-06-regular") == Decimal("132.69")
