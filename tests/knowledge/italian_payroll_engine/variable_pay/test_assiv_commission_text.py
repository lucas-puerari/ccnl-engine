"""2013 art. 34, PDF pp. 43-44: subordinate producers' monthly floor.

At level 4 in April 2026 the guaranteed monthly paga is EUR 1,468.88.
With an agreed fixed EUR 1,000 and EUR 100 commissions, the firm adds
EUR 368.88. The distinct extra-month and ferie rule is still open.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.event.facade import BonusEvent
from italian_payroll_engine.inputs import (
    CommissionFacts,
    EmploymentPeriod,
    WorkerCategory,
)
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_subordinate_producer_receives_the_monthly_minimum() -> None:
    """Fixed EUR 1,000 plus EUR 100 commission must reach EUR 1,468.88."""
    result = commercio_run(
        BonusEvent(date(2026, 4, 20), Decimal(100), kind="commission"),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"produttore_esattore"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(commission=CommissionFacts(fixed_part=Decimal(1000))),
    )
    assert result.period_gross == Decimal("1468.88")
    assert amounts(result, "allowance_commission_guarantee") == [Decimal("368.88")]


@pytest.mark.parametrize("average", ["1000", "1800"])
@pytest.mark.parametrize("kind", ["thirteenth", "fourteenth"])
def test_producer_extra_month_uses_annual_commissions_or_minimum(
    average: str, kind: str
) -> None:
    """Art. 34 p. 44: EUR 12,000/12 is below EUR 1,468.88.

    December's minimum is EUR 1,528.88, June's EUR 1,468.88.
    EUR 21,600/12 is above both. Neither adds the EUR 1,000 fixed part.
    """
    run = (
        PayrollRun.thirteenth(2026, 12)
        if kind == "thirteenth"
        else PayrollRun.fourteenth(2026, 6)
    )
    result = commercio_run(
        month=12 if kind == "thirteenth" else 6,
        run=run,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"produttore_esattore"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(
            commission=CommissionFacts(
                fixed_part=Decimal(1000), year_average=Decimal(average)
            )
        ),
    )
    minimum = Decimal("1528.88") if kind == "thirteenth" else Decimal("1468.88")
    assert result.period_gross == max(minimum, Decimal(average))


def test_producer_ferie_hold_annual_floor_instead_of_fixed_pay() -> None:
    """Art. 34 p. 44: two days add (1468.88 - 1000) * 2/26 = EUR 36.07."""
    result = commercio_run(
        LeaveTakenEvent(date(2026, 4, 10), LeaveBucket.FERIE, Decimal(2)),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"produttore_esattore"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(
            commission=CommissionFacts(
                fixed_part=Decimal(1000), year_average=Decimal(1000)
            )
        ),
    )
    assert amounts(result, "allowance_commission_average") == [Decimal("36.07")]


def test_a_producer_without_an_agreed_fixed_part_has_the_table_one() -> None:
    """No fixed part: the paga base of the level is the floor and the pay.

    The tredicesima is EUR 1,528.88 on commissions of 1,000 a month; two days
    of ferie at 1,800 add (1,800 - 1,468.88) x 2 / 26 = EUR 25.47.
    """
    december = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"produttore_esattore"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(commission=CommissionFacts(year_average=Decimal(1000))),
    )
    assert december.period_gross == Decimal("1528.88")
    april = commercio_run(
        LeaveTakenEvent(date(2026, 4, 10), LeaveBucket.FERIE, Decimal(2)),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"produttore_esattore"}),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        facts=PeriodFacts(commission=CommissionFacts(year_average=Decimal(1800))),
    )
    assert amounts(april, "allowance_commission_average") == [Decimal("25.47")]
