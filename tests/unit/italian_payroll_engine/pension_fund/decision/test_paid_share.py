"""Share of the pay of its month a run pays, for a fund due on that pay.

Previambiente art. 65 c. 8: the contributions of c. 5 are "commisurato alla
retribuzione corrisposta": the INPS base of the run over the gross of a
fully employed regular month, from zero to one.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.pension_fund.decision.services import paid_share

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(monthly: str, regular: str) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(monthly_gross=Decimal(monthly), regular_gross=Decimal(regular)),
    )


@pytest.mark.parametrize(
    ("monthly", "events", "regular", "share"),
    [
        ("2000", "-500", "2000", Decimal("0.75")),
        ("1000", "0", "2000", Decimal("0.5")),
        ("2000", "100", "2000", Decimal(1)),
        ("100", "-500", "2000", Decimal(0)),
        ("0", "0", "0", Decimal(1)),
        ("0.50", "0", "1", Decimal("0.50")),
    ],
    ids=[
        "unpaid_days",
        "partial_month",
        "at_most_one",
        "at_least_zero",
        "no_gross",
        "one_euro_regular",
    ],
)
def test_paid_share(monthly: str, events: str, regular: str, share: Decimal) -> None:
    """Previambiente art. 65 c. 8: 0.50 paid of 1 euro is a half share."""
    assert paid_share(_ctx(monthly, regular), Decimal(events)) == share
