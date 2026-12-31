"""Cooperative agriculture: daily quotas and Art. 62 nursery-worker sickness."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PeriodResult
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

_AGREEMENT = "cooperative-consorzi-agricoli"
_FIRST = date(2026, 3, 9)
pytestmark = pytest.mark.census("cooperative-consorzi-agricoli")


def test_quotas_still_require_daily_deduction_review() -> None:
    """Arts. 48 and 60: one hour of EUR 1,719.73 / 169 rounds to EUR 10.18."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.absence_rules.daily_divisor_method == "by_26"
    assert work.absence_rules.provenance is not None
    assert work.absence_rules.provenance.status == "derived"
    hourly = regular_period(
        ccnl_id=_AGREEMENT, month=3, events=(AbsenceEvent(_FIRST, Decimal(1)),)
    )
    assert hourly.unpaid_absence_deduction == Decimal("10.18")
    with pytest.raises(MissingRuleError, match="status derived"):
        regular_period(
            ccnl_id=_AGREEMENT,
            month=3,
            events=(AbsenceEvent(_FIRST, Decimal("6.5"), working_days=1),),
        )


def test_nursery_annual_cap_and_ordinary_retention() -> None:
    """Art. 62: 90 paid days per year, 180 protected days in 12 months."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    rules = work.sickness_rules_by_role["florovivaista"]
    assert rules.daily_share_annual_max_days == 90
    (window,) = rules.comporto_windows
    assert (window.comporto_days, window.window_months) == (180, 12)


def _nursery_sickness(last: int, *, recognized: bool) -> PeriodResult:
    """Run one explicitly identified nursery worker with a stated February wage.

    Returns:
        The March payroll result.
    """
    return regular_period(
        month=3,
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="4",
            seniority=new_hire(2026),
            category=WorkerCategory.OPERAIO,
            roles=frozenset({"florovivaista"}),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        events=(
            SicknessEpisode(
                "nursery",
                _FIRST,
                date(2026, 3, last),
                inps_recognized=recognized,
                contractual_daily_wage_by_year={2026: Decimal(80)},
            ),
        ),
    )


@pytest.mark.parametrize(
    ("last", "recognized", "expected"),
    [(11, True, 0), (12, False, 0), (12, True, 80)],
)
def test_recognized_sickness_reaches_back_to_day_one(
    last: int, recognized: bool, expected: int
) -> None:
    """Art. 62: four days x 25% x EUR 80 = EUR 80; three days or refusal = zero."""
    result = _nursery_sickness(last, recognized=recognized)
    supplement = sum(
        item.amount
        for item in result.pay_items
        if item.item_id.endswith(("_crnz", "_intg"))
    )
    assert supplement == Decimal(expected)


@pytest.mark.parametrize(
    ("last", "member", "indemnity", "top_up"),
    [
        (13, False, "47.49", "32.51"),
        (23, False, "522.36", "217.64"),
        (13, True, "47.49", "0"),
    ],
    ids=["day-4", "day-15", "cassa"],
)
def test_art_63_permanent_agricultural_injury(
    last: int, member: bool, indemnity: str, top_up: str
) -> None:
    """EUR 100 February wage: EUR 80 on day 4; EUR 100 from day 15.

    Day 4: 80 less 47.49 = 32.51 (was zero). Through day 15: eight
    payable 80 quotas and one 100 quota, less 522.36 INAIL = 217.64.
    A declared fund member's top-up does not enter payroll.
    """
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="4",
            seniority=new_hire(2026),
            category=WorkerCategory.OPERAIO,
            roles=frozenset({"operaio_agricolo"}),
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        employer=replace(EMPLOYER, extra_legem_fund_member=member),
        events=(
            WorkInjuryEvent(
                _FIRST,
                date(2026, 3, last),
                contractual_wage_by_year={2026: Decimal(100)},
            ),
        ),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("119.06")  # 3 x 60% x 1,719.73/26.
    assert decision.inputs["indemnity"] == Decimal(indemnity)
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal(top_up)
