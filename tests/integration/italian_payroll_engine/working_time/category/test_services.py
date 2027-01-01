"""The premium of a worker whose category is not known.

Terme art. 24, level 4 hired in January 2018: 1,627.86 / 173.33 = 9.3917 an
hour.  The two hours of Sunday are 28.18 for an operaio (50%), 30.99 for an
impiegato (65%), 18.78 without the premium.  The hours of weekday overtime
are at 40% for both, 26.30.  Laterizi level D, minimo and contingenza 1,895.11 /
174 = 10.8914: eight hours on a public holiday are paid on top, 87.13, and the
premium of 45% (operaio) or 50% (impiegato) is not chosen.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import (
    CalculationStatus,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRequiredFactError, MissingRuleError
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.working_time.category.services import (
    PREMIUM_CATEGORY_UNKNOWN,
)
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkKind,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.employment.builders import march_run
from tests.unit.italian_payroll_engine.working_time.category.builders import (
    LATERIZI,
    SUNDAY,
    TERME,
    WEEKDAY,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_D = Decimal
_SUNDAY = OvertimeEvent(SUNDAY, _D(2), kind=OvertimeKind.REST_DAY)
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _paid(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if "_evt0" in i.item_id]


def _asked(result: PeriodResult) -> list[str]:
    return [i.capability or "" for i in result.issues if i.code == _CODE]


_CODE = PREMIUM_CATEGORY_UNKNOWN


def test_a_premium_that_differs_is_left_out_and_asks_the_category() -> None:
    """The two hours alone, 18.78, and an incomplete issue naming the fact."""
    result = march_run(TERME, "4", None, _SUNDAY)

    assert _paid(result) == [_D("18.78")]
    (issue,) = (i for i in result.issues if i.code == _CODE)
    assert issue.status is CalculationStatus.INCOMPLETE
    assert (issue.fact, issue.capability) == ("category", "overtime")
    assert issue.message == (
        "the CCNL sets the premium of the rest_day overtime of 2026-03-15 by the "
        "category of the worker, which neither the level nor the request gives: "
        "the hours are paid without it; state Employment.category"
    )
    (decision,) = (d for d in result.decisions if d.reason_code == _CODE)
    assert decision.status is CalculationStatus.INCOMPLETE
    assert decision.capability == "overtime"
    assert decision.rule.endswith(":work_rules.time_supplements")
    assert decision.rule_version != "none"
    assert decision.inputs == {"category": "not_stated"}
    assert decision.amount == _D("18.78")
    assert "category" in {b.detail for b in result.blockers}


def test_the_hours_no_category_settles_are_still_named() -> None:
    """Terme does not say if the rest-day hours are paid on top of the pay."""
    event = HolidayWorkEvent(SUNDAY, hours=_D(8), kind=HolidayWorkKind.REST_DAY)

    stated, unknown = (march_run(TERME, "4", c, event) for c in (_O, None))

    code = "supplement_hours_not_posted"
    assert [i.message for i in unknown.issues if i.code == code] == [
        i.message for i in stated.issues if i.code == code
    ]
    assert code in {i.code for i in unknown.issues}
    assert _asked(unknown) == ["holiday_work"]


def test_the_hours_paid_on_top_are_kept() -> None:
    """Laterizi: the 87.13 of the hours of the holiday, whatever the category."""
    event = HolidayWorkEvent(SUNDAY, hours=_D(8), kind=HolidayWorkKind.HOLIDAY)

    result = march_run(LATERIZI, "D", None, event)

    assert _paid(result) == [_D("0.00"), _D("87.13")]
    assert _asked(result) == ["holiday_work"]
    (decision,) = (d for d in result.decisions if d.reason_code == _CODE)
    assert decision.amount == _D("87.13")


def test_a_premium_common_to_the_categories_is_paid() -> None:
    """Row 1 of the table is 40% in both columns: 26.25 and no question."""
    result = march_run(TERME, "4", None, OvertimeEvent(WEEKDAY, _D(2)))

    assert _paid(result) == [_D("26.25")]
    assert _asked(result) == []


def test_two_categories_with_bands_of_their_own_and_one_rate_are_alike() -> None:
    """Laterizi has no band for all: the weekday rate of the two is the same."""
    event = OvertimeEvent(WEEKDAY, _D(2))
    result = march_run(LATERIZI, "D", None, event)

    assert _paid(result) == _paid(march_run(LATERIZI, "D", _O, event))
    assert _paid(result) == _paid(march_run(LATERIZI, "D", _I, event))
    assert _asked(result) == []


def test_a_premium_of_one_category_only_is_asked() -> None:
    """Metalmeccanici artigiani: the Sunday band names the impiegati alone."""
    sunday = HolidayWorkEvent(SUNDAY, hours=_D(4), kind=HolidayWorkKind.SUNDAY)
    result = march_run("metalmeccanico-artigianato", "3", None, sunday)

    assert _paid(result) == [_D("0.00")]
    assert _asked(result) == ["holiday_work"]


@pytest.mark.parametrize(
    "event",
    [
        OvertimeEvent(SUNDAY, _D(2), kind=OvertimeKind.SUNDAY, multiplier=_D("1.5")),
        NightShiftEvent(WEEKDAY, supplement_amount=_D(10)),
        AbsenceEvent(WEEKDAY, _D(2)),
    ],
    ids=["multiplier", "amount", "absence"],
)
def test_a_value_the_caller_states_asks_nothing(event: WorkEvent) -> None:
    """No premium of the CCNL is due: the category changes nothing."""
    assert _asked(march_run(TERME, "4", None, event)) == []


def test_work_no_category_has_a_premium_for_is_refused() -> None:
    """The refusal of the CCNL without a rule stays, with its own message."""
    event = OvertimeEvent(WEEKDAY, _D(2), kind=OvertimeKind.MULTIWEEK)

    with pytest.raises(MissingRuleError, match="no first-tier percentage"):
        march_run(TERME, "4", None, event)


def test_the_role_is_asked_before_the_category() -> None:
    """Level 3 without the roles: the intermedi have a band of their own."""
    with pytest.raises(MissingRequiredFactError, match=r"Employment\.roles"):
        march_run(TERME, "3", None, _SUNDAY, roles=None)


def test_a_month_without_that_work_does_not_change() -> None:
    """The ordinary month raises no question of a premium."""
    assert _asked(march_run(TERME, "4", None)) == []
