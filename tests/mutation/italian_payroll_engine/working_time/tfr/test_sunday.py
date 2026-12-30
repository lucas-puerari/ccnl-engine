"""The pay of a Sunday with the rest on another day, in the TFR base.

The bands are those of Metalmeccanica Federmeccanica; the TFR rule is set by
the test: overtime out, the premiums in when the work is regular.  C3 at
2,241.07 a month over 173: 4 hours of overtime at 1.35 are 69.95, 8 ordinary
hours at 10% are 10.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.models import CCNL  # noqa: TC001
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands
from italian_payroll_engine.working_time.services import resolve_work_event
from italian_payroll_engine.working_time.tfr.models import (
    SupplementTfr,
    SupplementTfrRule,
)
from italian_payroll_engine.working_time.tfr.rules import TfrShare

_SUNDAY = date(2026, 9, 6)


def _ccnl(*, read: bool) -> CCNL:
    ccnl = load_ccnl("metalmeccanico-federmeccanica")
    rules = present(ccnl.work_rules)
    rule = SupplementTfrRule(
        overtime=SupplementTfr.EXCLUDED,
        premiums=SupplementTfr.IF_REGULAR,
        provenance=present(rules.sunday_holidays).provenance,
    )
    update = {"supplement_tfr": rule if read else None}
    return ccnl.model_copy(update={"work_rules": rules.model_copy(update=update)})


def _share(event: OvertimeEvent | HolidayWorkEvent, *, read: bool = True) -> TfrShare:
    ccnl = _ccnl(read=read)
    chain = MonthlyPayChain(
        base=Decimal("2211.43"), seniority=Decimal("29.64"), allowances=()
    )
    supplements = present(present(ccnl.work_rules).time_supplements)
    return resolve_work_event(
        event,
        CCNLOvertimeBands(supplements.overtime_bands),
        HourlyTerms(ccnl=ccnl, level_code="C3", chain=chain, pay_chain=chain),
    ).tfr


@pytest.mark.parametrize("kind", [OvertimeKind.SUNDAY, OvertimeKind.NIGHT_SUNDAY])
@pytest.mark.parametrize("regular", [None, True])
def test_the_overtime_of_a_sunday_is_overtime(
    kind: OvertimeKind, regular: bool | None
) -> None:
    """Out by the rule on overtime, regular or not, and without a notice."""
    event = OvertimeEvent(
        _SUNDAY,
        Decimal(4),
        kind=kind,
        in_periodic_shift=False,
        non_occasional=regular,
    )
    assert _share(event) == TfrShare()


@pytest.mark.parametrize(
    ("regular", "expected"),
    [
        pytest.param(True, TfrShare(included=Decimal("10.36")), id="regular"),
        pytest.param(False, TfrShare(), id="occasional"),
        pytest.param(None, TfrShare(unstated=Decimal("10.36")), id="unstated"),
    ],
)
def test_the_ordinary_hours_of_a_sunday_are_a_premium(
    regular: bool | None, expected: TfrShare
) -> None:
    """In the base when the work is regular, reported when it does not say."""
    event = HolidayWorkEvent(
        _SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY, regular=regular
    )
    assert _share(event) == expected


def test_both_pays_are_reported_while_the_clause_is_not_read() -> None:
    """The amounts of the notice are those paid: 69.95 and 10.36."""
    overtime = OvertimeEvent(
        _SUNDAY, Decimal(4), kind=OvertimeKind.SUNDAY, in_periodic_shift=False
    )
    ordinary = HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY)
    assert _share(overtime, read=False) == TfrShare(not_read=Decimal("69.95"))
    assert _share(ordinary, read=False) == TfrShare(not_read=Decimal("10.36"))
