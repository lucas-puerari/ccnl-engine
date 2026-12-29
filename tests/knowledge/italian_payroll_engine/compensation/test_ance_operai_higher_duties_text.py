"""Hours an operaio works on the duties of a higher level (Edilizia ANCE Art. 3).

Coordinated text of 2025, p. 10: "All'operaio che viene temporaneamente adibito a
mansioni per le quali è stabilita una retribuzione superiore a quella che
normalmente percepisce deve essere corrisposta la retribuzione propria delle
nuove mansioni durante il periodo per il quale vi resta adibito."

The minimi are those of 1 March 2026 and every hour is a 173rd of the month
(Art. 11), a 208th for the custodi, in cents as Allegato A prints it.  Amounts
worked out by hand.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.inputs import LevelHours
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("edilizia-ance")
_AT_4 = (LevelHours("4", Decimal(40)),)
_THIRD = "edilizia-ance 3 operaio"


def _paid(result: PeriodResult, *names: str) -> tuple[Decimal, ...]:
    found = {item.item_id.split("_2026")[0]: item.amount for item in result.pay_items}
    return tuple(found[name] for name in names)


def test_forty_hours_at_the_fourth_level_are_paid_at_it() -> None:
    """Level 3, 176 hours, 40 of them on duties of level 4.

    8.40 x 136 = 1,142.40 and 9.04 x 40 = 361.60; the ex
    contingenza 408.00 + 120.40.  The 4.95% and the 18.5% follow, on 2,032.40.
    """
    result = building_payslip(_THIRD, hours=176, at_levels=_AT_4)
    assert _paid(
        result, "base_salary", "allowance_CONTINGENZA", "riposi_annui", "cassa_edile"
    ) == (Decimal("1504.00"), Decimal("528.40"), Decimal("100.60"), Decimal("375.99"))
    plain = building_payslip(_THIRD, hours=176)
    # 26.00 of pay, 1.28 of riposi, 4.81 of the Cassa.
    assert result.period_gross - plain.period_gross == Decimal("32.09")


def test_the_territorial_allowance_is_the_one_of_the_level() -> None:
    """At Napoli the hour of the indennità territoriale is 1.439 and 1.545."""
    result = building_payslip(_THIRD, hours=176, at_levels=_AT_4, province="IT-NA")
    assert _paid(result, "allowance_its") == (Decimal("257.50"),)


def test_a_holiday_stays_at_the_level_of_the_employment() -> None:
    """8 paid hours of 2 June are at level 3: 8.40 x (120 + 8)."""
    result = building_payslip(_THIRD, 6, hours=160, at_levels=_AT_4, holidays=1)
    assert _paid(result, "base_salary") == (Decimal("1075.20") + Decimal("361.60"),)


def test_a_custode_at_the_second_level_changes_divisor() -> None:
    """5.81 x 168 hours of a 208th, 7.56 x 40 on the others."""
    result = building_payslip(
        "edilizia-ance D1 operaio",
        hours=208,
        at_levels=(LevelHours("2", Decimal(40)),),
    )
    assert _paid(result, "base_salary") == (Decimal("976.08") + Decimal("302.40"),)


def test_the_rail_site_allowance_is_on_the_pay_of_the_duties() -> None:
    """15% of (1,971.72 x 136 + 2,085.56 x 40) / 173 = 2,032.23."""
    result = building_payslip(
        f"{_THIRD} armamento_ferroviario", hours=176, at_levels=_AT_4
    )
    assert _paid(result, "cantiere_ferroviario") == (Decimal("304.83"),)


def test_part_time_hours_at_a_higher_level() -> None:
    """20 hours a week: 48 hours at level 3 and 40 at level 4."""
    result = building_payslip(_THIRD, hours=88, at_levels=_AT_4, weekly=20)
    assert _paid(result, "base_salary") == (Decimal("403.20") + Decimal("361.60"),)


def test_the_decision_names_the_hours() -> None:
    """The base salary says which hours are paid at which level."""
    result = building_payslip(_THIRD, hours=176, at_levels=_AT_4)
    decision = next(d for d in result.decisions if "hours_at_level_4" in d.inputs)
    assert decision.inputs["hours_at_level_4"] == 40


@pytest.mark.parametrize(
    ("worker", "level", "reason"),
    [
        (_THIRD, "2", "pays no more"),
        (_THIRD, "3", "pays no more"),
        ("portieri-fabbricati-confedilizia B2 operaio", "B1", "hold no clause"),
        ("edilizia-ance-impiegati 3 impiegato", "4", "by the hour of his level"),
    ],
)
def test_hours_no_clause_pays_are_refused(worker: str, level: str, reason: str) -> None:
    """The hours at another level are never left out in silence."""
    hours = (LevelHours(level, Decimal(40)),)
    with pytest.raises(InvalidInputError, match=reason):
        building_payslip(worker, hours=176, at_levels=hours)


def test_an_unknown_level_is_refused() -> None:
    """A level the CCNL does not have."""
    with pytest.raises(UnknownLevelError):
        building_payslip(_THIRD, hours=176, at_levels=(LevelHours("9", Decimal(1)),))
