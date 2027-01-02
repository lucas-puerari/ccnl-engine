"""TFR advances counted in the competence year of the run."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.severance.advance.inputs import TfrAdvanceEvent
from italian_payroll_engine.severance.advance.rules import advances_of_year, total
from italian_payroll_engine.severance.provision.models import (
    TfrAdvancePaid,
    TfrQuotaYtd,
)
from tests.unit.italian_payroll_engine.severance.builders import settlement_context


def test_year_advances_combine_opening_and_current_payments_in_date_order() -> None:
    """The prior year's advance is already netted out of the opening fund."""
    prior = TfrAdvancePaid(date(2025, 12, 20), Decimal(200))
    february = TfrAdvancePaid(date(2026, 2, 20), Decimal(100))
    early_march = TfrAdvancePaid(date(2026, 3, 5), Decimal(40))
    late_march = TfrAdvancePaid(date(2026, 3, 19), Decimal(30))
    zero = PeriodState.zero()
    opening = replace(
        zero,
        accrual=replace(
            zero.accrual,
            competence_runs=tuple(
                PayrollRunId(year, month, RunKind.REGULAR)
                for year, month in [(2025, 12), (2026, 1), (2026, 2)]
            ),
            tfr_quotas=(
                TfrQuotaYtd(2025, Decimal(300), (prior,)),
                TfrQuotaYtd(2026, Decimal(250), (february,)),
            ),
        ),
    )
    ctx = settlement_context(
        month=3,
        opening_state=opening,
        events=(
            TfrAdvanceEvent(late_march.paid_on, late_march.amount),
            TfrAdvanceEvent(early_march.paid_on, early_march.amount),
        ),
    )

    assert advances_of_year(ctx) == (february, early_march, late_march)


@pytest.mark.parametrize(
    ("amounts", "expected"),
    [((), Decimal(0)), ((Decimal("10.15"), Decimal("20.24")), Decimal("30.39"))],
)
def test_advance_total_is_a_decimal_even_without_payments(
    amounts: tuple[Decimal, ...], expected: Decimal
) -> None:
    """10.15 plus 20.24 is 30.39; an empty sum is a Decimal zero."""
    result = total(TfrAdvancePaid(date(2026, 2, 20), amount) for amount in amounts)

    assert isinstance(result, Decimal)
    assert result == expected
