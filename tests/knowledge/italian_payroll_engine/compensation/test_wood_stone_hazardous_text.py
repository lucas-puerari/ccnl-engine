"""2014 signed CCNL art. 80, PDF p. 67, wood sector only.

Eight actually worked hazardous hours at wood D, January 2026: EUR 1,639.71
monthly tabular wage / 174 * 8 * 10% = EUR 7.54. No such clause exists for
stone, even when the caller uses the wood condition code.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodResult
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import HardshipWorkEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_DAY = date(2026, 1, 15)
_EVENT = HardshipWorkEvent(_DAY, Decimal(8), ("lavori_nocivi_pericolosi",))


def _run(subsector: str, level: str, *events: HardshipWorkEvent) -> PeriodResult:
    """Run the month in the selected sector.

    Returns:
        The January payslip, or an input error if the sector has no clause.
    """
    return commercio_run(
        *events,
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


def test_wood_pays_only_stated_hazardous_hours() -> None:
    """Eight hours receive EUR 7.54, four hours EUR 3.77, none zero."""
    eight = _run("legno", "D", _EVENT)
    four = _run("legno", "D", HardshipWorkEvent(_DAY, Decimal(4), _EVENT.conditions))
    assert [
        i.amount for i in eight.pay_items if "lavori_nocivi_pericolosi" in i.item_id
    ] == [Decimal("7.54")]
    assert [
        i.amount for i in four.pay_items if "lavori_nocivi_pericolosi" in i.item_id
    ] == [Decimal("3.77")]
    assert not any(
        "lavori_nocivi_pericolosi" in i.item_id for i in _run("legno", "D").pay_items
    )


def test_wood_operaio_hot_room_gets_same_ten_percent() -> None:
    """Art. 80 p. 67 grants the hot-room operaio the same ten percent.

    'Agli operai costretti a lavorare in locali a temperatura superiore ai 40
    ... sarà ... l'indennità speciale di cui al comma precedente.'
    That paragraph fixes 10% of tabellare on actual hours.
    Caller certifies the hot-room condition and passes the existing code:
    eight hours x EUR 1,639.71 / 174 x 0.10 = EUR 7.54.
    """
    result = _run(
        "legno",
        "D",
        HardshipWorkEvent(_DAY, Decimal(8), ("lavori_nocivi_pericolosi",)),
    )
    assert [
        item.amount
        for item in result.pay_items
        if "lavori_nocivi_pericolosi" in item.item_id
    ] == [Decimal("7.54")]


def test_stone_does_not_inherit_wood_hazardous_pay() -> None:
    """A stone run rejects the unrecognised wood-only hazardous condition."""
    with pytest.raises(InvalidInputError, match="no hardship percentage"):
        _run("lapidei", "5", _EVENT)
