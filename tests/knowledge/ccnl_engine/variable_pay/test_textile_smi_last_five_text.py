"""Employer-stated settlements: renewal pp. 26, 33-34 replaced arts. 91-112."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.events import BonusEvent
from tests.knowledge.ccnl_engine.support import regular_period
from tests.knowledge.ccnl_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult

pytestmark = pytest.mark.census("tessile-smi")


def _run(amount: str | None = None, *, tfr: bool = True) -> PeriodResult:
    events = (
        (BonusEvent(date(2026, 4, 25), Decimal(amount), tfr_relevant=tfr),)
        if amount is not None
        else ()
    )
    return regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=4, events=events
    )


def test_impiegato_extra_ferie_paid_after_employer_approves_cash() -> None:
    """a1 declared reading, R 33: extra day pays 1853.17 / 173 * 8 = 85.70.

    Only the statutory four-week minimum cannot be bought out during service.
    """
    assert _run("85.70").period_gross - _run().period_gross == Decimal("85.70")
    assert tfr_quota(_run("85.70")) > tfr_quota(_run())


def test_intermedio_extra_ferie_paid_after_employer_approves_cash() -> None:
    """a1 declared reading, R 33: extra day is 8 * 1853.17 / 173 = 85.70."""
    assert _run("85.70").period_gross - _run().period_gross == Decimal("85.70")


def test_repealed_sixth_month_is_not_automatic() -> None:
    """a1: arts. 102/112 note 2 paid 1853.17 * .27 = 500.36 before 2025.

    R 26 abrogates both and R 34 has no note 2. In 2026 no event is generated:
    the 500.36 one-off is not owed: April gross is 1853.17 + 71.28 for
    Saturday 25 April = 1924.45, with zero sixth-month addition.
    """
    assert _run().period_gross == Decimal("1924.45")
    assert not [item for item in _run().pay_items if "cohort" in item.item_id]


def test_cig_holiday_employer_stated_inps_difference() -> None:
    """2022 art. 91 p. 95: 25 April after week two remains topped up.

    Illustrative net normal holiday EUR 71.28; INPS pays EUR 20 net:
    EUR 51.28 net difference. The employer states the separately calculated
    gross equivalent as a one-off; this example states EUR 51.28 gross.
    Other holidays after week two get no top-up. A gross one-off must not be
    confused with a computed net-to-gross conversion.
    """
    assert _run("51.28").period_gross - _run().period_gross == Decimal("51.28")
