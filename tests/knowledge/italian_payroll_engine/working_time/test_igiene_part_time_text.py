"""Servizi ambientali: part-time hours, the bank of hours and higher duties.

Art. 10 (pp. 28-29), on the hour of the "retribuzione globale", at C1 and 19
hours: 2228.83 / 169 = 13.19.  Supplementary work at 113% up to 40% of the
agreed hours of the year and 130% past it; hours added or moved by an elastic
clause at 120% and, for those moved, already in the month, 20%.  The premium
covers the other institutes "e legali", so the TFR stays as it is.

Art. 26 c. 4 (p. 89): hours put in the bank still pay the premium at once, here
the 20% of the overtime past 120 hours and the 33% past 150.

Appendix A art. 16 (p. 181): the pay of position B of the higher level from the
first day; C1 on B2 in September 2026, 2316.73 - 2148.77 = 167.96.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import HigherDuties, WeeklyHours
from tests.knowledge.italian_payroll_engine.igiene_cases import payslip, worker

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_DAY = date(2026, 9, 8)
_TEN = Decimal(10)


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        (
            OvertimeEvent(
                _DAY,
                _TEN,
                kind=OvertimeKind.SUPPLEMENTARY,
                supplementary_hours_before=Decimal(0),
                agreed_annual_hours=Decimal(988),
            ),
            "149.03",
        ),
        (
            OvertimeEvent(
                _DAY,
                _TEN,
                kind=OvertimeKind.SUPPLEMENTARY,
                supplementary_hours_before=Decimal("385.2"),
                agreed_annual_hours=Decimal(988),
            ),
            "149.03",
        ),
        (
            OvertimeEvent(
                _DAY,
                _TEN,
                kind=OvertimeKind.SUPPLEMENTARY,
                supplementary_hours_before=Decimal("395.2"),
                agreed_annual_hours=Decimal(988),
            ),
            "171.45",
        ),
        (OvertimeEvent(_DAY, _TEN, kind=OvertimeKind("elastica_aumento")), "158.26"),
        (
            OvertimeEvent(_DAY, _TEN, kind=OvertimeKind("elastica_collocazione")),
            "26.38",
        ),
    ],
    ids=["first_hours", "up_to_40_percent", "past_40_percent", "added", "moved"],
)
def test_ten_hours_of_a_part_time_worker(event: OvertimeEvent, amount: str) -> None:
    """Pp. 28-29: 40% of 988 hours is 395.2; 131.88 + 13%, 30% or 20% of it."""
    half = worker(
        weekly_hours=WeeklyHours(Decimal(19)),
        full_time_weekly_hours=WeeklyHours(Decimal(38)),
    )
    plain, paid = payslip(9, half), payslip(9, half, event)
    assert paid.period_gross - plain.period_gross == Decimal(amount)


@pytest.mark.parametrize(
    ("before", "amount"), [(120, "26.25"), (150, "43.32")], ids=["past_120", "past_150"]
)
def test_the_premium_of_banked_hours(before: int, amount: str) -> None:
    """P. 89 c. 4: "in ogni caso [...] il pagamento delle pertinenti maggiorazioni".

    2218.50 / 169 = 13.127 an hour, x 10 x 20% and 33%.
    """
    banked = OvertimeEvent(
        _DAY,
        _TEN,
        kind=OvertimeKind.WEEKDAY,
        yearly_overtime_hours_before=Decimal(before),
        banked=True,
    )
    plain, paid = payslip(9), payslip(9, None, banked)
    assert paid.period_gross - plain.period_gross == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "amount"), [("B2", "167.96"), ("B1", "396.52")], ids=["b2", "b1"]
)
def test_a_month_of_higher_duties(level: str, amount: str) -> None:
    """P. 181 c. 2: "il riconoscimento della posizione parametrale B"."""
    duties = (HigherDuties(level, date(2026, 8, 1)),)
    plain, paid = payslip(9), payslip(9, worker(higher_duties=duties))
    assert paid.period_gross - plain.period_gross == Decimal(amount)
