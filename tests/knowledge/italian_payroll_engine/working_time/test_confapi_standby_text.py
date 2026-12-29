"""Unionmeccanica-Confapi 3 July 2017, art. 28 (pp. 98-100): the standby.

Verbale of 17 June 2026: a week of 45.96 for levels 4 and 5, 53.45 above; 5.00
for each call.  The travel of a call is paid 85% of the hour, 2,285.84 / 173 =
13.213 for a level 5 with one scatto, and nothing of it enters the TFR base.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import StandbyEvent, StandbyKind
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_WEEK = StandbyEvent(
    date(2026, 9, 7),
    StandbyKind.WEEK,
    Decimal(1),
    calls=2,
    travel_hours=Decimal(2),
)
_DIRETTIVO = "personale_direttivo"


def test_the_travel_of_the_calls_and_the_tfr() -> None:
    """45.96 + 2 x 5.00 + 2 x 13.213 x 85% = 78.42.

    The TFR of the month is 2,285.84 / 13.5 less 0.5% of the INPS base, the
    standby in it: 169.32 - 11.82 = 157.50.
    """
    result = run(9, _WEEK)

    assert paid(result, "_evt0") == Decimal("78.42")
    assert paid(result, "tfr_2026-09-regular") == Decimal("157.50")


@pytest.mark.parametrize(
    ("roles", "asked"),
    [
        pytest.param(None, 1, id="not-stated"),
        pytest.param(frozenset(), 0, id="not-direttivo"),
    ],
)
def test_no_level_loses_the_standby(roles: frozenset[str] | None, asked: int) -> None:
    """A level 7 is paid 53.45: p. 99 does not say who the direttivi are."""
    week = StandbyEvent(date(2026, 9, 7), StandbyKind.WEEK, Decimal(1))
    result = run(9, week, level="7", roles=roles)

    assert paid(result, "_evt0") == Decimal("53.45")
    told = [i for i in result.issues if i.code == "standby_manager_unknown"]
    assert len(told) == asked
    assert not any(i.blocks for i in told)


def test_the_personale_direttivo_is_left_out() -> None:
    """P. 99: "Il personale direttivo è escluso"."""
    with pytest.raises(MissingRuleError, match=_DIRETTIVO):
        run(9, _WEEK, level="7", roles=frozenset({_DIRETTIVO}))
