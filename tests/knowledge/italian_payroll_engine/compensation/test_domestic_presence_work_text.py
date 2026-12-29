"""The work asked for in a night of presence, CCNL lavoro domestico.

Art. 11 c. 2 (text of 28 October 2025, PDF p. 22): "queste non saranno
considerate lavoro straordinario, bensì retribuite aggiuntivamente sulla base
delle retribuzioni previste per i lavoratori non conviventi, come da tabella C
allegata al presente contratto, con le eventuali maggiorazioni contrattuali e
limitatamente al tempo effettivamente impiegato".  Tabella C, 2026: 7.45 an
hour at level B super, 9.97 at D super.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import OvertimeEvent, PresenceWorkEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_LIVE_IN = "lavoro-domestico-convivente"
_HOURLY = "lavoro-domestico-non-convivente"
_DAY = date(2026, 3, 10)
_BOTH = [
    pytest.param(c, marks=pytest.mark.census(c), id=c) for c in (_LIVE_IN, _HOURLY)
]


def _month(ccnl_id: str, *events: WorkEvent) -> PeriodResult:
    return domestic_month(
        ccnl_id,
        "PRESENZA_NOTTE",
        3,
        *events,
        weekly_hours=Decimal(30),
        period=EmploymentPeriod(date(2025, 1, 1)),
        roles=frozenset(),
    )


def _work(
    hours: int, night: int, level: str = "BS", *, rest: bool = False
) -> PresenceWorkEvent:
    return PresenceWorkEvent(_DAY, Decimal(hours), Decimal(night), level, rest)


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    entries = result.ledger_entries
    return sum((e.amount for e in entries if e.account == account), Decimal(0))


@pytest.mark.parametrize(
    ("event", "paid", "tfr", "codes"),
    [
        pytest.param(
            _work(2, 2),
            "17.88",
            "1.32",
            {("presence_work_night_premium", False)},
            id="night",
        ),
        pytest.param(_work(2, 0), "14.90", "1.10", set(), id="evening"),
        pytest.param(_work(2, 2, rest=True), "23.84", "1.77", set(), id="holiday"),
    ],
)
@pytest.mark.parametrize("ccnl_id", _BOTH)
def test_the_work_in_a_presence_is_paid_by_the_table(
    ccnl_id: str,
    event: PresenceWorkEvent,
    paid: str,
    tfr: str,
    codes: set[tuple[str, bool]],
) -> None:
    """Two hours of level BS on top of the presence, inside the TFR.

    2 x 7.45 = 14.90; between 22 and 6 plus 20% (art. 14 c. 6) 17.88; on a
    Sunday or a holiday plus 60% alone (arts. 13 c. 4 and 16 c. 3) 23.84.  The
    TFR grows by the pay over 13.5.
    """
    plain, worked = _month(ccnl_id), _month(ccnl_id, event)
    amount = Decimal(paid)

    assert worked.period_net - plain.period_net == amount
    assert worked.period_gross - plain.period_gross == amount
    accrued = AccountKind.TFR_ACCRUAL
    grown = _account(worked, accrued) - _account(plain, accrued)
    assert abs(grown - Decimal(tfr)) <= Decimal("0.01")
    before = {i.code for i in plain.issues}
    assert {(i.code, i.blocks) for i in worked.issues if i.code not in before} == codes


def test_the_level_is_that_of_the_work_and_the_night_hours_alone_rise() -> None:
    """Three hours of D super, two at night: 9.97 x (3 + 2 x 20%) = 33.90."""
    result = _month(_LIVE_IN, _work(3, 2, "DS"))
    (decision,) = (d for d in result.decisions if d.reason_code == "presence_work_paid")
    (notice,) = (i for i in result.issues if i.code == "presence_work_night_premium")

    assert decision.amount == Decimal("33.90")
    assert "33.90 EUR" in notice.message
    assert "29.91 EUR without it" in notice.message


def test_the_work_in_a_presence_is_not_overtime() -> None:
    """An overtime event is refused, whatever the rate the caller states."""
    for event in (
        OvertimeEvent(_DAY, Decimal(2)),
        OvertimeEvent(_DAY, Decimal(2), Decimal("7.45"), Decimal("1.2")),
    ):
        with pytest.raises(InvalidInputError, match="not overtime"):
            _month(_LIVE_IN, event)


def test_only_a_worker_paid_for_a_presence_has_such_work() -> None:
    """Level BS is refused, and so is a file without a night of presence."""
    with pytest.raises(InvalidInputError, match="BS is not paid for a presence"):
        domestic_month(_LIVE_IN, "BS", 3, _work(2, 2))
    with pytest.raises(MissingRuleError, match="no work in a night of presence"):
        domestic_month(f"{_LIVE_IN}-orario-ridotto", "BS", 3, _work(2, 2))


def test_the_presence_has_no_hourly_pay_of_its_own() -> None:
    """Tabella C lists the levels A to DS alone."""
    with pytest.raises(InvalidInputError, match="PRESENZA_NOTTE has no hourly pay"):
        _month(_LIVE_IN, _work(2, 2, "PRESENZA_NOTTE"))
