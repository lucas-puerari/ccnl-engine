"""FISM: the pay of the month, the 13th, the part time and what is added to it.

CCNL of 28 May 2025 and economic accord of 7 July 2026, read on the page images.
Level VI is paid 1,659.55 a month, 1,699.55 from 1 September 2026; the hour of a
teacher of 32 hours is 1,659.55 / 139 = 11.939209.

- Art. 25 (p. 21): 15% on the supplementary hours, 8 x 11.939209 x 1.15 = 109.84.
- Art. 27.8 (p. 23): an apprentice of levels I-III has 90% in the first six months,
  95% in the second, then the whole; of levels IV-VIII 90% in the first year.
- Art. 34 (p. 29): the educators of the spring sections are paid level VI, on the 35
  hours of art. 56 b: an hour of overtime is 1,659.55 / 152 x 1.25 = 13.65.
- Art. 37 (p. 31): the pay of the higher level for the whole time, from six working
  days in a row.  Level IV at V from 9 to 18 March 2026, 9 days of 26: 1,555.07 x 6
  / 26 = 358.86, 1,639.76 x 9 / 26 = 567.61, 1,555.07 x 11 / 26 = 657.91.
- Art. 38 (p. 31): mixed duties for good are paid at the level of the main ones.
- Art. 48 (pp. 36-37): the coordination, in proportion to the hours, 13th included.
- Art. 49 (p. 37): a 13th of a month, in twelfths; with a change of hours the mean
  of the monthly hours by the hour of December: (6 x 139 + 6 x 69.5) / 12 = 104.25
  hours x 849.78 / 69.5 = 1,274.67.  Hired on 1 September: 1,699.55 x 4 / 12.
- Art. 52 (p. 38): a part-timer who replaces a colleague is paid the normal hours up
  to the full time.  16 hours, then 32 from 16 March, 14 days of 26: 829.78 x 12 / 26
  = 382.98 and 1,659.55 x 14 / 26 = 893.60.
- Art. 82 (p. 51): a fine of four hours of the paga base at most, 47.76, on
  1,659.55 alone for who has the salario di anzianità; a suspension of up to three
  twenty-sixths, 191.49.
- Art. 11 (p. 9): the dues of the delegation, whose amount the caller states.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.absence.inputs import DISCIPLINARY_SUSPENSION
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentChange,
    FixedTerm,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.fism_cases import (
    CCNL_ID,
    item,
    items,
    school,
    school_year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("scuole-materne-fism")

_DAY = date(2026, 3, 10)
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)


def _tfr(result: PeriodResult) -> list[object]:
    return [d.inputs["base"] for d in result.decisions if d.capability == "tfr"]


@pytest.mark.parametrize(
    ("level", "march", "september", "next_year"),
    [
        ("I", "1447.95", "1482.85", "1517.75"),
        ("II", "1504.68", "1540.94", "1577.20"),
        ("III", "1506.86", "1543.18", "1579.50"),
        ("IV", "1555.07", "1592.55", "1630.03"),
        ("V", "1639.76", "1679.76", "1719.76"),
        ("VI", "1659.55", "1699.55", "1739.55"),
        ("VII", "1824.19", "1868.15", "1912.11"),
        ("VIII", "1865.46", "1910.42", "1955.38"),
    ],
)
def test_the_minimum_of_the_level(
    level: str, march: str, september: str, next_year: str
) -> None:
    """Paid in March and September 2026; the last raise is of 1 September 2027."""
    (rules,) = (x for x in load_ccnl(CCNL_ID).levels if x.code == level)

    assert school(level=level, week=37).period_gross == Decimal(march)
    assert school(level=level, week=37, month=9).period_gross == Decimal(september)
    assert rules.base_salary.value_at(date(2027, 8, 31)) == Decimal(september)
    assert rules.base_salary.value_at(date(2027, 9, 1)) == Decimal(next_year)


@pytest.mark.parametrize(("hours", "paid"), [(16, "829.78"), (24, "1244.66")])
def test_a_part_timer_is_paid_in_proportion(hours: int, paid: str) -> None:
    """16 and 24 hours of 32."""
    assert school(hours=hours).period_gross == Decimal(paid)


@pytest.mark.parametrize(
    ("level", "track", "elapsed", "paid"),
    [
        ("I", "livelli_1_3", 5, "1303.16"),
        ("I", "livelli_1_3", 6, "1375.55"),
        ("I", "livelli_1_3", 12, "1447.95"),
        ("VI", "livelli_4_8", 11, "1493.60"),
        ("VI", "livelli_4_8", 12, "1659.55"),
    ],
)
def test_an_apprentice(level: str, track: str, elapsed: int, paid: str) -> None:
    """The last month of a step and the first of the next."""
    contract = Apprentice(months_elapsed=elapsed, track=track)
    result = school(level=level, contract_type=contract)

    assert item(result, "base_salary") == Decimal(paid)


def test_the_supplementary_hours() -> None:
    """The hour and 15%, out of the TFR: it settles every other institute."""
    event = OvertimeEvent(_DAY, Decimal(8), kind=OvertimeKind.SUPPLEMENTARY)
    result = school(event, hours=16)
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")

    assert item(result, "evt0") == Decimal("109.84")
    assert tfr.inputs["base"] == Decimal("829.78")


def test_a_part_timer_who_replaces_a_colleague() -> None:
    """The month at two schedules, no premium on the hours added."""
    change = EmploymentChange(date(2026, 3, 16), weekly_hours=WeeklyHours(Decimal(32)))
    march = school_year(change, hours=16)["03-regular"]

    assert march.period_gross == Decimal("1276.58")


def test_the_educators_of_the_spring_sections() -> None:
    """Level VI on 35 hours."""
    event = OvertimeEvent(_DAY, Decimal(1), kind=OvertimeKind.WEEKDAY)
    result = school(event, week=35)

    assert item(result, "base_salary") == Decimal("1659.55")
    assert item(result, "evt0") == Decimal("13.65")


def test_the_higher_duties_of_nine_days() -> None:
    """Level IV at level V from 9 to 18 March."""
    march = school_year(
        EmploymentChange(date(2026, 3, 9), level_code="V"),
        EmploymentChange(date(2026, 3, 19), level_code="IV"),
        level="IV",
        week=37,
    )["03-regular"]

    assert march.period_gross == Decimal("1584.38")


def test_the_thirteenth() -> None:
    """A month of December, and four twelfths for who is hired on 1 September."""
    assert school(run=_THIRTEENTH, month=12).period_gross == Decimal("1699.55")
    hired = school(run=_THIRTEENTH, month=12, hired=date(2026, 9, 1))
    assert hired.period_gross == Decimal("566.52")


def test_a_fixed_term_is_paid_like_the_others() -> None:
    """Art. 21.10 (p. 18): the same month, ferie, art. 65 days, 13th and TFR."""
    term = FixedTerm(renewals=0, term_ends_on=date(2027, 8, 31))
    for run, month in ((None, 3), (None, 8), (_THIRTEENTH, 12)):
        fixed = school(run=run, month=month, contract_type=term)
        permanent = school(run=run, month=month)
        assert fixed.period_gross == permanent.period_gross
        assert fixed.leave_balances == permanent.leave_balances
        assert _tfr(fixed) == _tfr(permanent)


def test_the_thirteenth_of_who_changes_the_hours() -> None:
    """32 hours to June, 16 from July."""
    change = EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(16)))

    assert school_year(change)["12-thirteenth"].period_gross == Decimal("1274.67")


_VI = {f"coordinatore_{n}_sezioni": f"{25 * n}.00" for n in range(1, 5)}
_VII = {f"coordinatore_{n}_sezioni": f"{12 * n}.00" for n in range(1, 11)}


@pytest.mark.parametrize(
    ("level", "role", "paid"),
    [
        ("V", "coordinatore_nido", "20.00"),
        *(("VI", role, paid) for role, paid in _VI.items()),
        *(("VII", role, paid) for role, paid in _VII.items()),
        ("VIII", "coordinatore", "30.00"),
    ],
)
def test_the_coordination(level: str, role: str, paid: str) -> None:
    """A month at full time, the 13th, and half of it on half the hours."""
    roles = frozenset({role})
    regular = school(level=level, week=37, roles=roles)
    thirteenth = school(level=level, week=37, roles=roles, run=_THIRTEENTH, month=12)
    half = school(level=level, week=36, hours=18, roles=roles)

    assert item(regular, "COORDINAMENTO") == Decimal(paid)
    assert item(thirteenth, "COORDINAMENTO") == Decimal(paid)
    assert item(half, "COORDINAMENTO") == Decimal(paid) / 2


def test_the_coordination_of_an_apprentice() -> None:
    """Arts. 27.8 and 40: 90% of 1,659.55 and of 100.00 in the first year."""
    result = school(
        roles=frozenset({"coordinatore_4_sezioni"}),
        contract_type=Apprentice(months_elapsed=3, track="livelli_4_8"),
    )

    assert result.period_gross == Decimal("1583.60")


def test_a_coordination_not_stated_is_named() -> None:
    """The run pays none and says so, without blocking."""
    result = school(level="VIII", week=37, roles=None)
    (issue,) = (i for i in result.issues if i.code == "uncommon_role_unstated")

    assert items(result, "COORDINAMENTO") == []
    assert "coordinatore (COORDINAMENTO, 30.00 a month)" in issue.message
    assert not issue.blocks


def test_the_fine_stops_at_four_hours_of_the_paga_base() -> None:
    """Hired in 2018: 1,721.55 a month, and the same 47.76."""
    fine = DisciplinaryFineEvent(_DAY, Decimal(100))

    assert item(school(fine, hired=date(2018, 1, 1)), "fine") == Decimal("47.76")


def test_a_suspension_of_three_days() -> None:
    """Three twenty-sixths."""
    event = AbsenceEvent(
        _DAY,
        Decimal("19.2"),
        end_date=date(2026, 3, 12),
        working_days=3,
        reason=DISCIPLINARY_SUSPENSION,
        no_pay_due=True,
    )

    assert item(school(event), "evt0") == Decimal("191.49")


def test_the_union_dues() -> None:
    """The amount of the delegation, in the month and with the 13th."""
    worker: dict[str, Any] = {
        "union_dues_from": date(2025, 1, 1),
        "union_dues_amount": Decimal("8.30"),
    }
    december = school(run=_THIRTEENTH, month=12, **worker)

    assert item(school(**worker), "union_dues") == Decimal("8.30")
    assert item(december, "union_dues") == Decimal("8.30")
    assert items(school(), "union_dues") == []
