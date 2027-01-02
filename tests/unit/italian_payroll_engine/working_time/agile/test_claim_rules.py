"""Direct checks for the formal agile work claim gate."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    BonusEvent,
    HardshipWorkEvent,
    OvertimeEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.working_time.agile.rules import (
    _restricted_claim,
    check_agile_claims,
)
from italian_payroll_engine.working_time.separate.inputs import (
    SeparateWorkEvent,
    SeparateWorkKind,
)
from tests.unit.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

_DAY = date(2026, 3, 10)
_OTHER = date(2026, 3, 11)


@pytest.mark.parametrize(
    ("event", "restricted"),
    [
        (SeparateWorkEvent(_DAY, Decimal(1), SeparateWorkKind.DETACHED_OVERTIME), True),
        (
            SeparateWorkEvent(_DAY, Decimal(1), SeparateWorkKind.ADDITIONAL_SERVICE),
            False,
        ),
        (
            TravelAllowanceEvent(
                _DAY, 2, False, "none", daily_amount=Decimal(25), not_travelled=True
            ),
            False,
        ),
        (TravelAllowanceEvent(_DAY, 1, True, "none", daily_amount=Decimal(25)), True),
        (OvertimeEvent(_DAY, Decimal(1)), True),
        (HardshipWorkEvent(_DAY, Decimal(1), ("rain",)), True),
        (BonusEvent(_DAY, Decimal(100)), False),
    ],
)
def test_only_restricted_work_claims_are_checked(
    event: WorkEvent, restricted: bool
) -> None:
    """Independent awards and non-work allowances are not agile work claims."""
    assert _restricted_claim(event) is restricted


def test_undated_travel_block_must_be_split_before_comparison() -> None:
    """One attribution date cannot establish every day's travel eligibility."""
    work = load_ccnl("istruzione-ricerca-aran").work_rules
    assert work is not None
    travel = TravelAllowanceEvent(_OTHER, 2, True, "none", daily_amount=Decimal(25))
    assert_refused(
        lambda: check_agile_claims(work, (_DAY,), (travel,)),
        "split travel into daily claims in a month with agile work",
        "PeriodFacts.events",
        "agile_work",
    )
    daily = TravelAllowanceEvent(_OTHER, 1, True, "none", daily_amount=Decimal(25))
    check_agile_claims(work, (_DAY,), (daily,))
    check_agile_claims(work, (), (travel,))
    check_agile_claims(None, (_DAY,), (travel,))
    check_agile_claims(
        work.model_copy(update={"agile_claim_exclusions": None}), (_DAY,), (travel,)
    )


def test_agile_gate_only_rejects_restricted_claim_on_same_date() -> None:
    """Confirmed on-site overtime may coexist with a different agile day."""
    work = load_ccnl("istruzione-ricerca-aran").work_rules
    assert work is not None
    bonus = BonusEvent(_DAY, Decimal(100))
    overtime = OvertimeEvent(_OTHER, Decimal(1))
    check_agile_claims(work, (_DAY,), (bonus, overtime))
    agile_overtime = OvertimeEvent(_DAY, Decimal(1))
    assert_refused(
        lambda: check_agile_claims(work, (_DAY,), (bonus, overtime, agile_overtime)),
        "OvertimeEvent is incompatible with agile work on 2026-03-10",
        "PeriodFacts.events",
        "agile_work",
    )
