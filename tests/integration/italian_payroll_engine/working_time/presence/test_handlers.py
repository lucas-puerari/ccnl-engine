"""Hand oracle: the work in a night of presence and what the run records.

CCNL lavoro domestico, art. 11 c. 2 and Tabella C 2026: 8.30 an hour at C super.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.facade import OvertimeEvent, PresenceWorkEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    WeeklyHours,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.integration.italian_payroll_engine.severance.settlement.test_services_wiring import (  # noqa: E501
    _run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 1, 13)


def _month(
    *events: WorkEvent, variant: str = "convivente", level: str = "PRESENZA_NOTTE"
) -> PeriodResult:
    return _run(
        ccnl_id=f"lavoro-domestico-{variant}",
        level_code=level,
        weekly_hours=WeeklyHours(Decimal(30)),
        contributable_hours=ContributableHours(Decimal(130)),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        events=events,
        run=PayrollRun.regular(2026, 1),
    )


def _work(day: date = _DAY, level: str = "CS", *, rest: bool = False) -> WorkEvent:
    return PresenceWorkEvent(day, Decimal(4), Decimal(3), level, rest)


@pytest.mark.parametrize(
    ("rest", "amount", "rate", "hours"),
    [(False, "38.18", "0.20", 3), (True, "53.12", "0.60", 4)],
)
def test_the_hours_are_posted_once_with_one_premium(
    amount: str, rate: str, hours: int, *, rest: bool
) -> None:
    """8.30 x (4 + 3 x 20%) = 38.18; on a rest day 8.30 x 4 x 160% = 53.12."""
    result = _month(_work(rest=rest))
    paid = Decimal(amount)

    (item,) = (i for i in result.pay_items if i.kind == "presence_work_earning")
    assert (item.amount, item.quantity) == (paid, Decimal(4))
    (entry,) = (
        e for e in result.ledger_entries if e.pay_item_kind == "presence_work_earning"
    )
    assert (entry.amount, entry.account) == (paid, AccountKind.CASH_EARNINGS)
    assert entry.source_item_id == item.item_id
    assert entry.entry_id.startswith("cash_")
    (decision,) = (d for d in result.decisions if d.reason_code == "presence_work_paid")
    assert decision.capability == "presence_work"
    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == paid
    assert decision.rule == "ccnl/lavoro-domestico-convivente"
    assert decision.rule_version
    assert decision.source is not None
    assert dict(decision.inputs) == {
        "level": "CS",
        "hourly_rate": Decimal("8.30"),
        "hours": Decimal(4),
        "premium_rate": Decimal(rate),
        "premium_hours": Decimal(hours),
    }


def test_the_notice_gives_both_amounts_and_does_not_block() -> None:
    """38.18 with the premium, 33.20 without it; none on a rest day."""
    code = "presence_work_night_premium"
    (notice,) = (i for i in _month(_work()).issues if i.code == code)

    assert notice.message == (
        "the work in the presence is paid 38.18 EUR, with the premium of the hours "
        "between 22 and 6; 33.20 EUR without it. The CCNL grants 'le eventuali "
        "maggiorazioni contrattuali' without naming them"
    )
    assert notice.capability == "presence_work"
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.CONDITION
    assert notice.blocks is False
    assert code not in {i.code for i in _month(_work(rest=True)).issues}


def test_the_refusals_name_the_field() -> None:
    """A level outside the table, another level of the worker, no rule."""
    with pytest.raises(InvalidInputError) as raised:
        _month(_work(level="CS_NOTTE"))
    assert str(raised.value).startswith("level CS_NOTTE has no hourly pay for the work")
    assert "the CCNL has A, AS, B, BS, C, CS, D, DS" in str(raised.value)
    assert raised.value.field == "PresenceWorkEvent.level_code"
    assert raised.value.feature == "presence_work"

    with pytest.raises(InvalidInputError) as raised:
        _month(_work(), level="BS_NOTTE")
    assert "PresenceWorkEvent is of level PRESENZA_NOTTE" in str(raised.value)
    assert raised.value.field == "PresenceWorkEvent"
    assert raised.value.feature == "presence_work"

    with pytest.raises(MissingRuleError) as missing:
        _month(_work(), variant="convivente-orario-ridotto", level="BS")
    assert missing.value.feature == "presence_work"
    assert missing.value.as_of == _DAY
    assert missing.value.ruleset == "ccnl/lavoro-domestico-convivente-orario-ridotto"
    assert missing.value.remediation == "state the hours as an OvertimeEvent"


def test_overtime_is_refused_on_the_level_of_the_presence_alone() -> None:
    """A night assistant and a presence without events run."""
    overtime = OvertimeEvent(_DAY, Decimal(2), Decimal(10), Decimal(1))
    with pytest.raises(InvalidInputError) as raised:
        _month(_work(), overtime)
    assert "state it as a PresenceWorkEvent" in str(raised.value)
    assert raised.value.field == "PeriodFacts.events"
    assert raised.value.feature == "overtime"
    assert _month(overtime, level="BS_NOTTE").period_gross > 0
