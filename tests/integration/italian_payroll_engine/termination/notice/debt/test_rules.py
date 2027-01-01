"""The pay on which a worker who resigns without notice owes the notice.

Farmacie private and rurali (H121, 7 September 2021): art. 75 (PDF p. 28)
withholds "una somma corrispondente alla retribuzione di fatto del periodo di
mancato preavviso", without the ratei that art. 69 (p. 27) adds to the
indemnity of the employer, "comprensiva dei ratei di 13a e 14a mensilità".
Agenti immobiliari art. 177 (p. 103) names the ratei for both.

By hand, level 1, hired on 1 June 2025, out on 10 March 2026, the EDR 10.33
on 13 months and the rest on 14, three months of notice:

- private 1429.19 + 530.45 + 10.33 = 1969.97; x 3 = 5909.91; with the ratei
  (1969.97 x 14 - 10.33) / 12 x 3 = 6892.31;
- rurali 1372.02 + 530.45 + 10.33 = 1912.80; x 3 = 5738.40; with the ratei
  6692.22.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

_ACT = date(2026, 3, 10)
_HIRED = date(2025, 6, 1)


def _amount(ccnl_id: str, level: str, cause: TerminationCause) -> tuple[str, Decimal]:
    result = terminate(Leaver(ccnl_id, level, _HIRED), _ACT, cause)
    (found,) = [
        d for d in result.decisions if d.capability == "termination_notice" and d.amount
    ]
    assert found.amount is not None
    return found.reason_code, found.amount


@pytest.mark.census("farmacie-private-h121")
def test_farmacie_private_debt_is_without_the_ratei() -> None:
    """5909.91 withheld from the worker, 6892.31 owed by the employer."""
    ccnl_id = "farmacie-private-h121"

    assert _amount(ccnl_id, "1", TerminationCause.RESIGNATION) == (
        "notice_withheld_from_worker",
        Decimal("5909.91"),
    )
    assert _amount(ccnl_id, "1", TerminationCause.DISMISSAL) == (
        "notice_indemnity_due",
        Decimal("6892.31"),
    )


@pytest.mark.census("farmacie-rurali-sussidiate-h121")
def test_farmacie_rurali_debt_is_without_the_ratei() -> None:
    """5738.40 withheld from the worker, 6692.22 owed by the employer."""
    ccnl_id = "farmacie-rurali-sussidiate-h121"

    assert _amount(ccnl_id, "1", TerminationCause.RESIGNATION) == (
        "notice_withheld_from_worker",
        Decimal("5738.40"),
    )
    assert _amount(ccnl_id, "1", TerminationCause.DISMISSAL) == (
        "notice_indemnity_due",
        Decimal("6692.22"),
    )


def test_the_debt_holds_the_ratei_where_the_clause_names_them() -> None:
    """Agenti immobiliari level II, thirty days: 2206.00 x 14 / 12."""
    ccnl_id = "agenti-immobiliari-fiaip"

    assert _amount(ccnl_id, "II", TerminationCause.RESIGNATION) == (
        "notice_withheld_from_worker",
        Decimal("2573.67"),
    )
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.notice is not None
    assert not work.notice.worker_debt_without_ratei


@pytest.mark.census("metalmeccanico-confapi")
def test_the_other_reading_of_the_suspension() -> None:
    """Confapi level 5, 45 days: 15 unworked, 1238.16; with 11 sick, 2146.15."""
    ended = date(2026, 9, 30)
    result = run(
        9,
        NoticeIndemnityEvent(date(2026, 8, 31)),
        SicknessEpisode("s", date(2026, 9, 10), date(2026, 9, 20)),
        ended=ended,
        ended_by=TerminationCause.RESIGNATION,
    )
    (issue,) = [
        i for i in result.issues if i.code == "notice_resignation_suspension_reading"
    ]

    assert issue.capability == "termination_notice"
    assert issue.message == (
        "the CCNL says that days not worked suspend the notice, without saying "
        "that it is of a dismissal alone: read for a resignation too, the worker "
        "would owe 2146.15 for 26 unworked days. The amounts shown do not suspend "
        "it: 1238.16 for 15 days"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.RULE
    assert issue.blocks is False
    assert issue.source is not None


@pytest.mark.census("metalmeccanico-confapi")
def test_no_absence_no_other_reading() -> None:
    """The same resignation without a sickness: one debt, one reading."""
    result = run(
        9,
        NoticeIndemnityEvent(date(2026, 8, 31)),
        ended=date(2026, 9, 30),
        ended_by=TerminationCause.RESIGNATION,
    )
    codes = [i.code for i in result.issues]

    assert "notice_owed_by_worker" in codes
    assert "notice_resignation_suspension_reading" not in codes


def test_a_debt_counted_in_scheduled_hours_states_them() -> None:
    """Footwear: two weeks of 40 hours, less the four of Monday 9 March."""
    hours = tuple(map(Decimal, (4, 10, 8, 10, 8, 0, 0)))
    result = commercio_run(
        NoticeIndemnityEvent(date(2026, 3, 8), withheld_from_worker=True),
        ccnl_id="calzaturiero-assocalzaturifici",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2025, 9, 1),
            date(2026, 3, 9),
            TerminationCause.RESIGNATION,
            False,
        ),
        full_time_week_days=5,
        work_pattern=WorkPattern(weekday_hours=hours),
    )
    (debt,) = [
        d for d in result.decisions if d.reason_code == "notice_withheld_from_worker"
    ]

    assert debt.inputs["unworked_hours"] == 76


def test_a_debt_in_scheduled_hours_without_the_hours_is_not_priced() -> None:
    """Footwear counts the hours of each weekday, which are not stated."""
    result = commercio_run(
        NoticeIndemnityEvent(date(2026, 3, 8), withheld_from_worker=True),
        ccnl_id="calzaturiero-assocalzaturifici",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2025, 9, 1),
            date(2026, 3, 9),
            TerminationCause.RESIGNATION,
            False,
        ),
        full_time_week_days=5,
    )

    assert "notice_work_pattern_unknown" in {i.code for i in result.issues}
    assert "notice_withheld_from_worker" not in {
        d.reason_code for d in result.decisions
    }
