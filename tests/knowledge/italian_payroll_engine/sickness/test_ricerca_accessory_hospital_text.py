"""Research sickness: 1996 art. 38, collection p. 89, and 2002 art. 17(9).

Collection p. 66; 2024 art. 131, PDF p. 156. The monthly professional
allowance of EUR 124.26 is accessory pay. Its daily share is EUR 4.14
(124.26 / 30). Day hospital and certified hospital-equivalent care retain it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")
_DAY = date(2026, 3, 2)


def _payment(episode: SicknessEpisode) -> tuple[Decimal, Decimal]:
    result = commercio_run(episode, ccnl_id="enti-ricerca-aran", level_code="III")
    deducted = (i.amount for i in result.pay_items if i.kind == "absence_deduction")
    sick_pay = (i.amount for i in result.pay_items if i.kind == "sickness_item")
    return sum(deducted, Decimal(0)), sum(sick_pay, Decimal(0))


def test_first_day_loses_only_accessory_and_hospital_keeps_it() -> None:
    """Ordinary: EUR 108.17 - 4.14 = 104.03; hospital: EUR 108.17."""
    ccnl = load_ccnl("enti-ricerca-aran")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.sickness_rules is not None
    assert ccnl.work_rules.sickness_rules.first_days_without_accessory_pay == 10
    allowance = next(a for a in ccnl.levels if a.code == "III").fixed_allowances[0]
    assert allowance.accessory_pay
    assert _payment(SicknessEpisode("ordinary", _DAY, _DAY)) == (
        Decimal("108.17"),
        Decimal("104.03"),
    )
    for episode in (
        SicknessEpisode("hospital", _DAY, _DAY, hospital_stays=((_DAY, _DAY),)),
        SicknessEpisode("day_hospital", _DAY, _DAY, excluded_comporto_days=(_DAY,)),
        SicknessEpisode("service_cause", _DAY, _DAY, service_cause=True),
    ):
        assert _payment(episode) == (Decimal("108.17"), Decimal("108.17"))


def test_qualifying_recovery_after_hospital_keeps_accessory() -> None:
    """Two protected days: (2,892.11 + 229.04 + 124.26) * 2 / 30 = 216.36."""
    next_day = date(2026, 3, 3)
    episode = SicknessEpisode(
        "hospital_and_recovery",
        _DAY,
        next_day,
        hospital_stays=((_DAY, _DAY),),
        convalescence=((next_day, next_day),),
    )
    deducted, sick_pay = _payment(episode)
    assert deducted == sick_pay == Decimal("216.36")
