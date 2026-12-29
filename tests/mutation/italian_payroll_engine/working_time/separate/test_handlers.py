"""Hand oracle: the work apart from the normal hours, Informatica PMI (Unimatica).

Table of 1 January 2022, "straordinario non collegato con normale orario lavoro:
a) se diurno, con minimo di due ore di retribuzione 31%".  Level 5, July 2026,
no scatti: 2,065.18 / 169 = 12.22 an hour; one hour worked, two paid at 1.31:
32.02.  Occasional overtime stays out of the TFR base (art. 2120 c. 2 c.c.): the
accrual only loses the 0.50% of 32.02 (L. 297/1982), 0.16.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import (
    SeparateWorkEvent,
    SeparateWorkKind,
    SeparateWorkTime,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.working_time.separate.models import SeparateWork
from tests.mutation.italian_payroll_engine.working_time.standby.test_handlers import (
    _account,
    _run,
)

_DAY = date(2026, 7, 7)
_ID = "informatica-pmi-unimatica"
_DETACHED = SeparateWorkKind.DETACHED_OVERTIME
_RATE = {
    "kind": "detached_overtime",
    "time": "day",
    "rate": {
        "periods": [{"valid_from": "2022-01-01", "valid_until": None, "value": "0.31"}]
    },
    "provenance": {"status": "missing"},
}

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


def test_an_hour_is_paid_as_the_two_of_the_minimum() -> None:
    """The item, the decision and the posting have the 32.02."""
    result = _run(SeparateWorkEvent(_DAY, Decimal(1), _DETACHED), level="5", ccnl=_ID)
    item_id = "2026-07-regular_evt0_detached_overtime"
    (item,) = (i for i in result.pay_items if i.item_id == item_id)
    (entry,) = (e for e in result.ledger_entries if e.source_item_id == item_id)
    (decision,) = (d for d in result.decisions if d.reason_code == "separate_work_paid")

    assert (item.kind, item.amount, item.quantity, item.source) == (
        "overtime_earning",
        Decimal("32.02"),
        Decimal(2),
        "detached_overtime: 2 h at 12.22 and 31%",
    )
    assert (entry.account, entry.amount) == (
        AccountKind.CASH_EARNINGS,
        Decimal("32.02"),
    )
    assert (decision.capability, decision.status, decision.amount) == (
        "overtime",
        CalculationStatus.FINAL,
        Decimal("32.02"),
    )
    assert dict(decision.inputs) == {
        "hours_worked": Decimal(1),
        "hours_paid": Decimal(2),
        "hourly_base": Decimal("12.22"),
        "rate": Decimal("0.31"),
    }
    assert decision.source is not None
    assert decision.source.page == "12"


def test_the_pay_is_in_the_gross_and_out_of_the_tfr() -> None:
    """The contributions and the tax grow, the TFR loses the 0.50%."""
    event = SeparateWorkEvent(_DAY, Decimal(1), _DETACHED)
    without = _run(level="5", ccnl=_ID)
    paid = _run(event, level="5", ccnl=_ID)

    assert paid.period_gross - without.period_gross == Decimal("32.02")
    for account, change in (
        (AccountKind.EMPLOYEE_CONTRIBUTIONS, Decimal("3.04")),
        (AccountKind.TFR_ACCRUAL, Decimal("-0.16")),
    ):
        assert _account(paid, account) - _account(without, account) == change
    assert _account(paid, AccountKind.ORDINARY_TAX) > _account(
        without, AccountKind.ORDINARY_TAX
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "time"),
    [
        pytest.param(_ID, "5", SeparateWorkTime.HOLIDAY, id="no-rate"),
        pytest.param(
            "metalmeccanico-federmeccanica", "C3", SeparateWorkTime.DAY, id="no-clause"
        ),
    ],
)
def test_without_a_rate_the_run_stops(
    ccnl: str, level: str, time: SeparateWorkTime
) -> None:
    """The caller is told to state an ordinary overtime."""
    with pytest.raises(
        MissingRuleError, match=f"no pay for detached_overtime by {time.value}"
    ) as raised:
        _run(
            SeparateWorkEvent(_DAY, Decimal(1), _DETACHED, time), level=level, ccnl=ccnl
        )

    assert raised.value.feature == "overtime"
    assert raised.value.as_of == _DAY
    assert raised.value.remediation == "state the hours as an OvertimeEvent"


@pytest.mark.parametrize(
    ("hours", "kind", "time", "field"),
    [
        pytest.param("0", "detached_overtime", "day", "hours", id="no-hours"),
        pytest.param("24.5", "detached_overtime", "day", "hours", id="over-a-day"),
        pytest.param("1", "overtime", "day", "kind", id="unknown-kind"),
        pytest.param("1", "detached_overtime", "evening", "time", id="unknown-time"),
    ],
)
def test_the_event_is_checked(hours: str, kind: str, time: str, field: str) -> None:
    """The hours of one day, a kind and a time of the enums."""
    with pytest.raises(InvalidInputError, match=f"SeparateWorkEvent.{field}"):
        SeparateWorkEvent(
            _DAY,
            Decimal(hours),
            kind,  # type: ignore[arg-type]
            time,  # type: ignore[arg-type]
        )


def test_the_clause_has_one_rate_for_a_kind_and_a_time() -> None:
    """The same kind at night is another rate; twice by day is an error."""
    night = SeparateWork.model_validate({"rates": [_RATE, {**_RATE, "time": "night"}]})
    found = night.rate_of(_DETACHED, SeparateWorkTime.NIGHT)

    assert found is not None
    assert (found.time, found.minimum_hours) == (SeparateWorkTime.NIGHT, None)
    assert night.rate_of(SeparateWorkKind.ON_CALL_REMOTE, SeparateWorkTime.DAY) is None
    with pytest.raises(ValidationError, match="one rate for a kind and a time"):
        SeparateWork.model_validate({"rates": [_RATE, _RATE]})
