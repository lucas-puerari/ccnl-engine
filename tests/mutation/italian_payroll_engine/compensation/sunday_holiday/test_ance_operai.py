"""Edilizia ANCE Art. 17: the holidays of the operai on a Sunday are hours.

'Il trattamento economico per le festività di cui al punto 3) è dovuto anche
nel caso in cui tali festività coincidano con il sabato o la domenica': the
8 holiday hours the run states pay them; no daily quota is paid apart and
no limitation is recorded.  25 April 2027 is a Sunday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import regular_period


def test_the_clause_lists_the_holidays_of_point_3() -> None:
    """Eleven national holidays and the patron saint."""
    rules = load_ccnl("edilizia-ance").work_rules
    assert rules is not None
    assert rules.sunday_holidays is not None

    assert len(rules.sunday_holidays.holidays) == 12
    assert rules.sunday_holidays.divisor is None


def test_an_operaio_takes_no_sunday_quota_apart() -> None:
    """April 2027, 160 hours: the holiday is in the hours, nothing else."""
    result = regular_period(
        employment=Employment(
            ccnl_id="edilizia-ance",
            level_code="2",
            category=WorkerCategory.OPERAIO,
            seniority=SeniorityFact.since(
                date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            roles=frozenset(),
        ),
        year=2027,
        month=4,
        ordinary_hours_worked=ContributableHours(Decimal(160)),
    )

    assert not [i for i in result.pay_items if i.item_id.startswith("sunday_holiday")]
    assert "sunday_holiday_ccnl_clause" not in {lim.id for lim in result.limitations}
