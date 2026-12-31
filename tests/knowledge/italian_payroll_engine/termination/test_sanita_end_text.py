"""Comparto Sanità: the end of the employment and what matures, by the text.

CCNL 27.10.2025 (pages of the PDF):

- Art. 53 cc. 1-2 (p. 80): 2, 3 and 4 months up to five years, up to ten and
  beyond; "In caso di dimissioni del dipendente i termini di cui al comma 1 sono
  ridotti alla metà".
- Art. 53 c. 9 (p. 81): the indemnity on the fixed pay and the accessory pay of
  a hospital stay; art. 40 c. 5 (p. 59): the same indemnity to the worker
  permanently unfit for any work.
- Art. 35 cc. 2-4 (p. 52): 28 days of ferie on five days, 32 on six; 26 and 30
  in the first three years.
- Art. 35 c. 7 (p. 53): "La frazione di mese superiore a quindici giorni è
  considerata a tutti gli effetti come mese intero".
- Art. 35 c. 11 (p. 53): the days left are paid only at the end, on the
  retribuzione of c. 1, a day being 1/26 of it (art. 59 c. 3, p. 87).
- Art. 60 c. 4 (p. 88): "un dodicesimo per ogni mese intero di servizio prestato
  e, per le frazioni di mese, in ragione di un trecentosessantacinquesimo per i
  giorni prestati nel mese".
- Art. 25 c. 8 (p. 37): a withdrawal in probation pays "i ratei della tredicesima
  mensilità ove maturati".
- Art. 51 c. 1 a) (p. 74): a fixed-term worker has the ferie "in proporzione alla
  durata del servizio prestato", of the 26 or 30 days of the first three years.
- Art. 62 c. 1 (p. 89): the increases of the tabellare "hanno effetto
  integralmente [...] sull'indennità premio di servizio, sul trattamento di fine
  rapporto".
- Art. 12 (p. 20): the union dues on the delegation of the worker.

A nurse has 2,298.21 a month and 2,174.27 of tredicesima.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import PayrollRun, PeriodResult
from italian_payroll_engine.events import LeaveTakenEvent, NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    PublicEndOfService,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.sanita_cases import run

pytestmark = pytest.mark.census("sanita-aran")

_END = date(2026, 3, 31)


def _nurse(hired: date, **worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere"}),
        employment_period=EmploymentPeriod(hired),
        **worker,
    )


@pytest.mark.parametrize(
    ("hired", "cause", "amount"),
    [
        (2023, TerminationCause.DISMISSAL, "4958.80"),
        (2018, TerminationCause.DISMISSAL, "7438.20"),
        (2010, TerminationCause.DISMISSAL, "9917.60"),
        (2023, TerminationCause.RESIGNATION, "2479.40"),
        (2018, TerminationCause.RESIGNATION, "3719.10"),
        (2010, TerminationCause.RESIGNATION, "4958.80"),
    ],
    ids=["2-months", "3-months", "4-months", "resign-1", "resign-1.5", "resign-2"],
)
def test_the_indemnity_of_the_notice(
    hired: int, cause: TerminationCause, amount: str
) -> None:
    """2,298.21 plus 2,174.27 / 12 of tredicesima is 2,479.3992 a month."""
    withheld = cause is TerminationCause.RESIGNATION or None
    result = run(
        3,
        NoticeIndemnityEvent(_END, withheld_from_worker=withheld),
        hired=date(hired, 1, 1),
        ended=_END,
        ended_by=cause,
    )
    amounts_of_notice = {
        d.amount for d in result.decisions if d.capability == "termination_notice"
    }

    assert Decimal(amount) in amounts_of_notice


@pytest.mark.parametrize(
    "cause",
    [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION],
    ids=["employer", "worker"],
)
def test_research_probation_ends_without_notice(cause: TerminationCause) -> None:
    """Research Art. 8 c. 6, PDF pp. 19-20: either party may withdraw in probation.

    March is fully worked: 26744.35 / 12 + 1200 / 13 + 1% of tabular pay
    gives 2343.30 before the public TFR reduction and final accruals.
    """
    result = run(
        3,
        NoticeIndemnityEvent(_END),
        level="RICERCATORE_SANITARIO",
        roles=frozenset(),
        hired=date(2026, 3, 1),
        ended=_END,
        ended_by=cause,
        probation_until=date(2026, 4, 30),
        fixed_term=FixedTerm(term_ends_on=date(2026, 12, 31)),
    )
    (decision,) = (d for d in result.decisions if d.capability == "termination_notice")

    assert (decision.reason_code, decision.amount) == (
        "notice_not_owed_in_probation",
        Decimal(0),
    )
    assert sum(
        item.amount
        for item in result.pay_items
        if item.kind in {"base_salary_earning", "fixed_allowance_earning"}
    ) == Decimal("2343.30")


def test_fixed_term_resignation_notice() -> None:
    """Art. 51 c. 4, PDF p. 76: 91 days give six blocks, halved to three.

    Three calendar days of (2,298.21 + 2,174.27 / 12) / 30 are 247.94.
    Counting the incomplete block would give four days and 330.59.
    """
    result = run(
        3,
        NoticeIndemnityEvent(_END, withheld_from_worker=True),
        hired=date(2026, 2, 1),
        ended=_END,
        ended_by=TerminationCause.RESIGNATION,
        fixed_term=FixedTerm(term_ends_on=date(2026, 5, 2)),
    )

    assert Decimal("247.94") in {
        d.amount for d in result.decisions if d.capability == "termination_notice"
    }


@pytest.mark.parametrize(
    ("week_days", "hired", "days"),
    [
        (5, 2015, "28"),
        (5, 2024, "26"),
        (6, 2015, "32"),
        (6, 2024, "30"),
        (4, 2015, "22.4"),
        (4, 2024, "20.8"),
    ],
    ids=[
        "five-days",
        "five-days-first-job",
        "six-days",
        "six-days-first-job",
        "four-days",
        "four-days-first-job",
    ],
)
def test_the_ferie_of_the_year(week_days: int, hired: int, days: str) -> None:
    """A month matures a twelfth; Art. 27 c. 4, PDF p. 40 scales 28 or 26 by 4/5."""
    result = _nurse(date(hired, 1, 1), full_time_week_days=week_days)
    (ferie,) = (
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.FERIE
    )

    assert round(ferie * 12, 6) == Decimal(days)


def test_vertical_work_prorates_annual_leave_by_days() -> None:
    """2019-2021 Art. 75 c. 9, PDF p. 112: 28 x 3/5 / 12 = 1.4 days.

    Three six-hour days are half of the full-time hours, but 3/5 of the days.
    """
    result = _nurse(
        date(2018, 1, 1),
        full_time_week_days=5,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        work_pattern=WorkPattern(
            weekday_hours=tuple(map(Decimal, (6, 6, 6, 0, 0, 0, 0)))
        ),
    )
    (ferie,) = (
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.FERIE
    )

    assert ferie == Decimal("1.4")


def test_the_ferie_of_a_fixed_term_worker() -> None:
    """Six months hired on 1 January: 26/12 of a day for March."""
    contract = FixedTerm(term_ends_on=date(2026, 6, 30))
    result = run(3, hired=date(2026, 1, 1), fixed_term=contract)
    (ferie,) = (b.accrued for b in result.leave_balances)

    assert round(ferie * 12, 6) == 26


@pytest.mark.parametrize(
    ("day", "twelfths"), [(16, 26), (17, 0)], ids=["16-days", "15-days"]
)
def test_the_ferie_of_the_month_of_the_hiring(day: int, twelfths: int) -> None:
    """Hired on 16 March: sixteen days, a whole month; on the 17th none."""
    result = run(3, hired=date(2026, 3, day))
    (ferie,) = (b.accrued for b in result.leave_balances)

    assert round(ferie * 12, 6) == twelfths


def test_whole_days_of_old_leave_during_notice_reduce_cashout() -> None:
    """Arts. 36 c. 1 and 53 c. 6, PDF pp. 55 and 80: approved leave counts in notice.

    Five carried days plus 28/12 accrued days are worth 648.21 at 2298.21/26.
    Taking two whole days leaves 5 + 28/12 - 2 days, worth 471.43 at exit.
    """
    notice = NoticeIndemnityEvent(date(2026, 1, 31))
    leave = LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.FERIE, Decimal(2))
    carried = LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(60), Decimal(0))
    before, after = (
        run(3, notice, *events, hired=date(2023, 1, 1), ended=_END, leave=(carried,))
        for events in ((), (leave,))
    )

    assert paid(before, "leave_ferie_2026-03-regular") == Decimal("648.21")
    assert paid(after, "leave_ferie_2026-03-regular") == Decimal("471.43")
    (decision,) = (d for d in after.decisions if d.capability == "termination_notice")
    assert (decision.reason_code, decision.amount) == ("notice_worked", Decimal(0))


def test_the_ferie_left_at_the_end() -> None:
    """The 28/12 of March: 2.3333 days of 2,298.21 / 26."""
    result = run(3, hired=date(2018, 1, 1), ended=_END)

    assert paid(result, "leave_ferie_2026-03-regular") == Decimal("206.25")


@pytest.mark.parametrize(
    "probation_until", [None, date(2026, 5, 12)], ids=["confirmed", "in-probation"]
)
def test_the_tredicesima_of_a_part_of_the_year(probation_until: date | None) -> None:
    """12 January to 20 March: 2,174.27 x (1/12 + 40/365), February whole."""
    result = run(
        3,
        hired=date(2026, 1, 12),
        ended=date(2026, 3, 20),
        ended_by=TerminationCause.RESIGNATION,
        probation_until=probation_until,
    )

    assert paid(result, "extra_month_thirteenth_2026-03-regular") == Decimal("419.47")


def test_the_dues_of_the_delegation() -> None:
    """15.00 a month off the net from March, none on the tredicesima."""
    dues = {"union_dues_amount": Decimal(15), "union_dues_from": date(2026, 3, 1)}
    hired = date(2018, 1, 1)
    december = PayrollRun.thirteenth(2026, 12)

    assert amounts(_nurse(hired, **dues), "union_dues") == [Decimal(15)]
    assert amounts(_nurse(hired, month=12, run=december, **dues), "union_dues") == []


def test_the_end_of_service_is_on_the_tabellare_in_force() -> None:
    """2.50% of 80% of 2,298.21 is 45.96.

    The worker pays it under the TFS (the premio di servizio); under the TFR the
    gross is cut by the same amount (DPCM 20 December 1999 art. 1 c. 3).
    """
    hired = date(2000, 1, 1)  # A permanent hire eligible for TFS.
    premio, tfr = (
        _nurse(hired, public_end_of_service=regime)
        for regime in (PublicEndOfService.TFS, PublicEndOfService.TFR_INPS)
    )

    contributions = paid(premio, "inps_employee_2026-03-regular") - paid(
        tfr, "inps_employee_2026-03-regular"
    )
    assert contributions == Decimal("45.96")
    assert tfr.period_gross == Decimal("2298.21") - Decimal("45.96")
