"""Telecomunicazioni art. 36 cc. 10-11: the company pay of a sick worker.

Coordinated text of the CCNL of 11 November 2025, PDF p. 96: "Nel caso di
assenza per malattia al lavoratore non in prova [...] 180 giorni di calendario
ad intera retribuzione; [...] 185 giorni di calendario al 50%".

Level C1, 1,988.73 a month, 76.49 a day over 26.  Sick from Monday 2 to Friday
20 March 2026: 17 working days of six a week, 1,300.32.  The worker in
probation has no company pay and loses them; the others lose nothing.  For a
whole month past the 180th day the half is due, 994.37, and 994.36 is lost.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")


def _lost(month: int, first: date, last: date, period: EmploymentPeriod) -> Decimal:
    """Return the pay the month loses: the absence less what is paid for it.

    Returns:
        The pay taken off less the waiting days, the INPS and the company pay.
    """
    result = run_tlc(
        month,
        events=(SicknessEpisode("s", first, last),),
        period=period,
    )
    paid = {i.item_id: i.amount for i in result.pay_items if "_evt" in i.item_id}
    return 2 * paid[f"2026-{month:02d}-regular_evt0_abs"] - sum(
        paid.values(), Decimal(0)
    )


def test_no_company_pay_in_probation() -> None:
    """Hired on 1 January with six months of probation."""
    period = EmploymentPeriod(date(2026, 1, 1), probation_until=date(2026, 6, 30))

    assert _lost(3, date(2026, 3, 2), date(2026, 3, 20), period) == Decimal("1300.32")


def test_whole_pay_after_probation() -> None:
    """The first 180 days of the three years."""
    period = EmploymentPeriod(date(2025, 1, 1))

    assert _lost(3, date(2026, 3, 2), date(2026, 3, 20), period) == Decimal("0.00")


def test_half_pay_after_180_days() -> None:
    """From 1 January: September is past 240 days, 180 and the 60 of c. 22."""
    period = EmploymentPeriod(date(2025, 1, 1))

    assert _lost(9, date(2026, 1, 1), date(2026, 9, 30), period) == Decimal("994.36")


@pytest.mark.parametrize(
    ("first", "rate"),
    [(date(2022, 3, 1), 100), (date(2024, 3, 1), 50)],
    ids=["out-of-the-window", "in-the-window"],
)
def test_the_days_of_the_last_three_years_count(first: date, rate: int) -> None:
    """Art. 36 c. 11, p. 96: 250 days, more or less than three years before.

    Of a long illness 60 days are left out (c. 22): 190 are past the 180 at 100%.
    """
    work = bundled_repository().load_ccnl("telecomunicazioni-asstel").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    day = date(2026, 3, 2)
    earlier = SicknessEpisode("old", first, first + timedelta(days=249))
    episode = SicknessEpisode("new", day, day)
    treatment = CumulativeTreatment(
        rules, rules.cumulation, episode, (earlier,), SicknessWorker()
    )

    assert treatment.paid_rate(day) * 100 == Decimal(rate)
