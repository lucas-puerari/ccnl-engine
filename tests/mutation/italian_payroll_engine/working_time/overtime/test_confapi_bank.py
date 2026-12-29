"""Immediate bank premium: two hours at EUR 10 pay EUR 24 ordinary, EUR 2 banked.

Art. 29 p. 102: banked overtime pays half the 20% weekday premium,
not the ordinary hour; residual rest credit and its later payout are separate.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from tests.integration.italian_payroll_engine.period.degraded import (
    DEGRADED,
    DegradedRepository,
)
from tests.mutation.italian_payroll_engine.working_time.overtime.test_policies import (
    _overtime_paid,
    _run,
)


def test_paid_and_banked_months() -> None:
    """March EUR 24 paid; April EUR 2 banked (2 x 10 x 20% x 50%)."""
    paid = _run(
        OvertimeEvent(date(2026, 3, 10), Decimal(2), Decimal(10)),
        "metalmeccanico-confapi",
        "5",
    )
    banked = _run(
        OvertimeEvent(date(2026, 4, 10), Decimal(2), Decimal(10), banked=True),
        "metalmeccanico-confapi",
        "5",
        month=4,
    )
    assert _overtime_paid(paid) == Decimal("24.00")
    assert _overtime_paid(banked) == Decimal("2.00")
    assert any(d.reason_code == "overtime_bank_premium" for d in banked.decisions)


def test_derived_hourly_rate_decision_uses_banked_amount() -> None:
    """Two hours at EUR (2195.87 + EDR 10.33) / 173 pay EUR 2.55 (half 20%)."""
    banked = _run(
        OvertimeEvent(date(2026, 3, 10), Decimal(2), banked=True),
        "metalmeccanico-confapi",
        "5",
    )
    assert _overtime_paid(banked) == Decimal("2.55")
    assert any(
        d.reason_code == "ccnl_hourly_rate_derived" and d.amount == Decimal("2.55")
        for d in banked.decisions
    )


def test_night_bank_uses_its_own_premium() -> None:
    """Two night hours at EUR 10 pay EUR 5 (2 x 10 x 50% x 50%)."""
    banked = _run(
        OvertimeEvent(
            date(2026, 3, 10),
            Decimal(2),
            Decimal(10),
            kind=OvertimeKind.NIGHT,
            banked=True,
        ),
        "metalmeccanico-confapi",
        "5",
    )
    assert _overtime_paid(banked) == Decimal("5.00")


def test_bank_not_assumed_for_other_agreements() -> None:
    """A two-hour bank election without an agreement bank rule cannot pay EUR 2."""
    with pytest.raises(MissingRuleError, match="the hours are to be paid"):
        _run(
            OvertimeEvent(date(2026, 3, 10), Decimal(2), Decimal(10), banked=True),
            "commercio-confcommercio",
            "4",
        )


def test_bank_election_is_boolean() -> None:
    """A string election cannot silently turn EUR 24 into EUR 2."""
    with pytest.raises(InvalidInputError, match="banked"):
        OvertimeEvent(date(2026, 3, 10), Decimal(2), Decimal(10), banked="yes")  # type: ignore[arg-type]


def test_bank_without_a_rule_names_the_gap() -> None:
    """The rejection cites the event date, the capability and the remedy."""
    day = date(2026, 3, 10)
    with pytest.raises(MissingRuleError) as raised:
        _run(
            OvertimeEvent(day, Decimal(2), Decimal(10), banked=True),
            "commercio-confcommercio",
            "4",
        )
    error = raised.value
    assert error.as_of == day
    assert error.feature == "overtime"
    assert "no overtime bank" in error.detail


def test_bank_decision_cites_the_bank_share() -> None:
    """Art. 29: the decision records 2 hours, the 0.50 share and EUR 2.00."""
    banked = _run(
        OvertimeEvent(date(2026, 3, 10), Decimal(2), Decimal(10), banked=True),
        "metalmeccanico-confapi",
        "5",
    )
    decision = next(
        d for d in banked.decisions if d.reason_code == "overtime_bank_premium"
    )
    assert decision.capability == "overtime"
    assert decision.status is CalculationStatus.FINAL
    assert decision.rule.endswith(":work_rules.time_supplements.overtime_bank_share")
    assert decision.rule_version
    assert decision.inputs == {"hours": Decimal(2), "premium_share": Decimal("0.50")}
    assert decision.source is not None
    assert decision.source.page
    assert decision.amount == Decimal("2.00")


def test_no_hour_is_taken_out_of_a_level_paid_nothing() -> None:
    """Telecomunicazioni C3 has no pay for the overtime: half of nothing."""
    event = OvertimeEvent(date(2026, 3, 10), Decimal(2), Decimal(10), banked=True)
    result = _run(event, "telecomunicazioni-asstel", "C3")
    assert _overtime_paid(result) == Decimal("0.00")


def _premium_alone_with_a_bank(ccnl: CCNL) -> CCNL:
    """Give the CCNL half a premium in the bank and bands without the hour.

    Returns:
        A copy of ``ccnl``.
    """
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    old = ccnl.work_rules.time_supplements
    bands = tuple(b.model_copy(update={"hour_paid": False}) for b in old.overtime_bands)
    new = old.model_copy(
        update={"overtime_bands": bands, "overtime_bank_share": Decimal("0.50")}
    )
    rules = ccnl.work_rules.model_copy(update={"time_supplements": new})
    return ccnl.model_copy(update={"work_rules": rules})


def test_a_band_of_the_premium_alone_banks_half_of_it() -> None:
    """Two hours at EUR 10, 35% without the hour: half of EUR 7.00."""
    result = _run(
        OvertimeEvent(date(2026, 3, 10), Decimal(2), Decimal(10), banked=True),
        DEGRADED,
        "1",
        repo=DegradedRepository(_premium_alone_with_a_bank),
    )
    assert _overtime_paid(result) == Decimal("3.50")
