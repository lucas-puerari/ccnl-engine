"""AIOP-ARIS Art. 43 p. 60: 'non più di due episodi morbosi'."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_two_or_three_illnesses_at_the_inps_limit() -> None:
    """89 + 87 earlier days; July 1 is day 181, with A1 quota 1506.44 / 26."""
    first = SicknessEpisode("a", date(2026, 1, 1), date(2026, 3, 30))
    second = SicknessEpisode("b", date(2026, 4, 1), date(2026, 6, 26))
    current = SicknessEpisode("c", date(2026, 6, 27), date(2026, 7, 1))
    zero = PeriodState.zero()
    opening = replace(
        zero, accrual=replace(zero.accrual, sickness_episodes=(first, second))
    )
    third, relapse = (
        commercio_run(
            event,
            month=7,
            ccnl_id="sanita-privata-aiop-aris",
            level_code="A1",
            category=WorkerCategory.OPERAIO,
            opening=opening,
        )
        for event in (current, replace(current, relapse_of="b"))
    )
    assert third.period_gross == Decimal("1506.44")
    assert relapse.period_gross == Decimal("1564.38")
    assert (
        third.unpaid_absence_deduction
        == relapse.unpaid_absence_deduction
        == Decimal("57.94")
    )


def test_therapy_only_spell_leaves_one_of_two_illnesses_available() -> None:
    """After 180 INPS days, second illness pays 1506.44 / 26; third pays zero."""
    first = SicknessEpisode("a", date(2026, 1, 1), date(2026, 1, 4))
    day = date(2026, 2, 2)
    second = SicknessEpisode("therapy", day, day, excluded_comporto_days=(day,))
    now = date(2026, 3, 10)
    current = SicknessEpisode("next", now, now, prior_inps_days_in_year=180)
    zero = PeriodState.zero()
    second_illness, third_illness = (
        commercio_run(
            current,
            ccnl_id="sanita-privata-aiop-aris",
            level_code="A1",
            category=WorkerCategory.OPERAIO,
            opening=replace(
                zero, accrual=replace(zero.accrual, sickness_episodes=(first, spell))
            ),
        )
        for spell in (second, replace(second, ended_on=date(2026, 2, 3)))
    )
    assert second_illness.unpaid_absence_deduction == Decimal("57.94")
    assert third_illness.unpaid_absence_deduction == Decimal("57.94")
    assert second_illness.period_gross == Decimal("1564.38")
    assert third_illness.period_gross == Decimal("1506.44")
