"""Fiavet signed 2019 arts. 59, 189, 190, pp. 31 and 72-73.

Ordinary notice starts on the first or sixteenth; its duration depends on
level and service, and an unworked period takes normal pay. An apprentice
withdrawal notice instead runs 30 days from the end of training.
Renewal Art. 174 c. 5 preserves the protected parent's notice indemnity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "agenzie-viaggio-fiavet"
_ACT = date(2026, 3, 10)
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def _regular_notice(
    hired: date, cause: TerminationCause, *, protected: bool = False
) -> PeriodResult:
    period = EmploymentPeriod(
        hired,
        _ACT,
        cause,
        False,
        naspi_case=NaspiCase.PROTECTED_MATERNITY if protected else None,
    )
    event = NoticeIndemnityEvent(
        _ACT,
        withheld_from_worker=True
        if cause is TerminationCause.RESIGNATION and not protected
        else None,
    )
    return run(
        "regular", 3, ccnl=_AGREEMENT, hired=hired, period=period, events=(event,)
    )


def test_notice_table_has_all_three_tenure_bands_for_both_causes() -> None:
    """The signed table groups levels; 60 and 120 months are inclusive."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.notice is not None
    groups = {b.levels for b in work.notice.bands}
    assert groups == {("QA", "QB"), ("1",), ("2", "3"), ("4", "5"), ("6S", "6", "7")}
    expected = [
        [(4, 0), (5, 0), (6, 0)],
        [(2, 0), (3, 0), (4, 0)],
        [(1, 0), (0, 45), (2, 0)],
        [(0, 20), (0, 30), (0, 45)],
        [(0, 15), (0, 20), (0, 20)],
    ]
    for first, durations in zip(("QA", "1", "2", "4", "6S"), expected, strict=True):
        bands = [b for b in work.notice.bands if b.levels[0] == first]
        assert [b.up_to_months for b in bands] == [60, 120, None]
        assert [(b.months, b.days) for b in bands] == durations
        assert all(
            set(b.causes) == {TerminationCause.DISMISSAL, TerminationCause.RESIGNATION}
            for b in bands
        )


def test_unworked_notice_is_paid_on_dismissal_and_withheld_on_resignation() -> None:
    """Level 4 under five years: 1640.69 x 14/12 x 20/30 = EUR 1276.09."""
    hired = date(2025, 1, 1)
    paid = _regular_notice(hired, TerminationCause.DISMISSAL)
    debt = _regular_notice(hired, TerminationCause.RESIGNATION)
    assert amount(paid, "_evt0") == Decimal("1276.09")
    assert amount(debt, "notice_worker_debt_2026-03-regular") == Decimal("1276.09")
    decision = next(
        d for d in paid.decisions if d.reason_code == "notice_indemnity_due"
    )
    assert decision.inputs["notice_first_day"] == "2026-03-16"
    assert decision.inputs["notice_last_day"] == "2026-04-04"


def test_protected_resignation_pays_the_contractual_dismissal_band() -> None:
    """Three EUR 33.05 increments; (1640.69 + 99.15) x 14/12 x 45/30."""
    paid = _regular_notice(
        date(2016, 1, 1), TerminationCause.RESIGNATION, protected=True
    )
    assert amount(paid, "_evt0") == Decimal("3044.72")
    assert not any(i.item_id.startswith("notice_worker_debt_") for i in paid.pay_items)


def test_apprenticeship_notice_runs_for_thirty_days_from_the_training_end() -> None:
    """At month 35: 90% of 1640.69 = 1476.62; 1476.62 x 14/12 = 1722.72."""
    end = date(2026, 3, 31)
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        hired=date(2023, 4, 1),
        ended=end,
        events=(NoticeIndemnityEvent(_ACT),),
        employment={
            "contract_type": Apprentice(
                months_elapsed=35,
                training_ends_on=end,
                hired_on_unemployment_benefit=False,
            )
        },
    )
    assert amount(result, "_evt0") == Decimal("1722.72")
    decision = next(
        d for d in result.decisions if d.reason_code == "notice_indemnity_due"
    )
    assert decision.inputs["notice_first_day"] == "2026-04-01"
    assert decision.inputs["notice_last_day"] == "2026-04-30"
