"""School 2007 agreement: Art. 55 p. 57 and Art. 20 p. 32."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_school_selected_ata_35_hours_keeps_full_monthly_pay() -> None:
    """Art. 55 cc. 1-2: school selects the eligible ATA worker for 35 hours.

    2026 Table A2, assistant 0-8: annual EUR 20,260.00 / 12 = 1,688.33.
    A selected 35-hour worker gets the same monthly tabellare as a 36-hour
    colleague: the reduced week is full time, not 35/36 part time.
    """

    def pay(selected: bool) -> PeriodResult:
        return commercio_run(
            ccnl_id="istruzione-ricerca-aran",
            level_code="ASSISTENTE",
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            weekly_hours=WeeklyHours(Decimal(35)) if selected else None,
            full_time_weekly_hours=WeeklyHours(Decimal(35)) if selected else None,
        )

    ordinary = pay(False)
    selected = pay(True)

    def base(result: PeriodResult) -> Decimal:
        return next(
            i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
        )

    assert base(ordinary) == base(selected) == Decimal("1688.33")


def test_school_injury_continues_entire_fixed_pay() -> None:
    """Art. 20 cc. 1, 3: injury until recovery pays the whole monthly salary.

    Table A2 2026 collaborator 0-8: EUR 18,175.08 / 12 = 1,514.59;
    in a full February injury the entire month's fixed salary remains payable.
    """
    result = commercio_run(
        WorkInjuryEvent(date(2026, 2, 1), date(2026, 2, 28)),
        month=2,
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    fixed_pay = sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.startswith("base_salary")
            or i.item_id.endswith(("_crnz", "_intg"))
        ),
        Decimal(0),
    ) - sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_abs")),
        Decimal(0),
    )
    assert fixed_pay == Decimal("1514.59")
