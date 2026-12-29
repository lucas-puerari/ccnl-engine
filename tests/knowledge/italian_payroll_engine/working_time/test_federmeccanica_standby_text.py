"""Federmeccanica 22 November 2025, Title III art. 6 (p. 119): standby calls.

From the call to the place and back "verrà riconosciuto un trattamento pari
all'85% della normale retribuzione oraria lorda senza maggiorazioni".  C3 with
one scatto from June 2026: 2,241.07 / 173 = 12.954162 an hour.  A worked day of
standby with one call and an hour and a half of travel: 7.00 + 5.00 of the call
+ 12.954162 x 1.5 x 85% = 16.52, 28.52.  "I trattamenti economici di cui al
presente articolo" are out of the TFR: 2,241.07 / 13.5 less 0.5% of the pay that
bears contributions, 166.0052 - 11.2054 = 154.80, and 166.0052 - 11.3480 =
154.66 with the 28.52.

"Il personale direttivo è escluso dall'applicazione della presente normativa".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import StandbyEvent, StandbyKind
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    paid,
    run,
)

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_DAY = date(2026, 6, 9)


def _standby(calls: int = 0, travel: str | None = None) -> StandbyEvent:
    hours = None if travel is None else Decimal(travel)
    return StandbyEvent(_DAY, StandbyKind.WORKED_DAY, Decimal(1), calls, hours)


def test_the_travel_of_a_call() -> None:
    """16.52 for an hour and a half, asked for when it is not stated."""
    stated = run(6, _standby(1, "1.5"))
    assert paid(stated, "_evt0") == Decimal("28.52")
    assert paid(run(6), "tfr_2026-06-regular") == Decimal("154.80")
    assert paid(stated, "tfr_2026-06-regular") == Decimal("154.66")
    assert "travel_hours" not in {issue.fact for issue in stated.issues}
    (issue,) = [i for i in run(6, _standby(1)).issues if i.fact == "travel_hours"]
    assert issue.code == "standby_travel_hours_unknown"
    assert paid(run(6, _standby(1, "0")), "_evt0") == Decimal("12.00")


def test_a_manager_has_no_standby() -> None:
    """The role is out of the clause; an A1 without it has the band, 8.03."""
    with pytest.raises(MissingRuleError, match="personale_direttivo"):
        run(
            6,
            _standby(),
            level="A1",
            category=IMPIEGATO,
            roles=frozenset({"personale_direttivo"}),
        )
    other = run(6, _standby(), level="A1", category=IMPIEGATO, roles=frozenset())
    assert paid(other, "_evt0") == Decimal("8.03")


def test_the_run_asks_when_the_worker_may_be_a_manager() -> None:
    """An A1 without stated roles is paid and asked for them; a C3 is not."""

    def codes(level: str) -> set[str]:
        result = run(6, _standby(), level=level, category=IMPIEGATO)
        assert paid(result, "_evt0")
        return {issue.code for issue in result.issues}

    assert "standby_manager_unknown" in codes("A1")
    assert "standby_manager_unknown" not in codes("C3")
