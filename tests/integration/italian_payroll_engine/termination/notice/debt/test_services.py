"""The notice indemnity a worker who resigns without notice owes.

Poste Italiane level D (art. 83): a resignation owes one month of notice,
2,147.715 a month, 2,147.72.  A resignation received and effective on
30 June 2026 works none of it; the month is paid 3,681.80, the pay and six
twelfths of the 13th and of the 14th (art. 68: from January).

- Not stated whether the employer withholds it: the issue names the fact.
- Not withheld: a nil final decision, the net unchanged.
- Withheld: a provisional decision of 2,147.72 and a line of 2,147.72 on
  the net, 2,885.24 - 2,147.72 = 737.52; gross and employer cost unchanged,
  no base moves.
- Hired on 26 June: the net of the run, 249.79, is withheld and the
  rest is reported as owed.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.decision.models import (
    CalculationStatus,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ENDED = date(2026, 6, 30)
_LINE = "notice_worker_debt_2026-06-regular"


def _run(withheld: bool | None, started: date = date(2025, 1, 1)) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=_ENDED,
            employment=Employment(
                ccnl_id="poste-italiane-k700",
                level_code="D",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    started,
                    _ENDED,
                    ended_by=TerminationCause.RESIGNATION,
                    just_cause=False,
                ),
                seniority=SeniorityFact.since(
                    started, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(1000)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(_ENDED, withheld_from_worker=withheld),)
            ),
        )
    )


def _notice(result: PeriodResult) -> list[tuple[str, CalculationStatus, Decimal]]:
    return [
        (d.reason_code, d.status, d.amount or Decimal(0))
        for d in result.decisions
        if d.capability == "termination_notice"
    ]


def _line(result: PeriodResult) -> Decimal | None:
    return next((i.amount for i in result.pay_items if i.item_id == _LINE), None)


def test_unstated_the_issue_names_the_fact() -> None:
    """Whether the employer withholds is the caller's to state."""
    result = _run(None)

    (issue,) = (i for i in result.issues if i.code == "notice_owed_by_worker")
    assert issue.fact == "withheld_from_worker"
    assert "2147.72" in issue.message
    assert _line(result) is None


def test_not_withheld_the_net_is_unchanged() -> None:
    """A nil final decision and no line."""
    result = _run(False)

    assert _notice(result) == [
        ("notice_not_withheld", CalculationStatus.FINAL, Decimal(0))
    ]
    assert _line(result) is None
    assert result.period_net == Decimal("2885.24")


def test_withheld_from_the_net_only() -> None:
    """2,885.24 - 2,147.72 = 737.52; gross, cost and bases unchanged."""
    kept, withheld = _run(False), _run(True)

    assert _notice(withheld) == [
        (
            "notice_withheld_from_worker",
            CalculationStatus.PROVISIONAL,
            Decimal("2147.72"),
        )
    ]
    assert _line(withheld) == Decimal("2147.72")
    assert withheld.period_net == Decimal("737.52")
    assert withheld.period_gross == kept.period_gross
    assert withheld.period_employer_cost == kept.period_employer_cost
    assert withheld.contribution_breakdown == kept.contribution_breakdown
    assert withheld.tax_computation == kept.tax_computation


def test_what_the_net_does_not_cover_is_reported() -> None:
    """Hired on 26 June: 249.79 withheld, the net left at zero."""
    result = _run(True, started=date(2026, 6, 26))

    assert _line(result) == Decimal("249.79")
    assert result.period_net == Decimal(0)
    (issue,) = (i for i in result.issues if i.code == "notice_worker_debt_residual")
    assert issue.status is CalculationStatus.PROVISIONAL
    assert "1897.93" in issue.message
