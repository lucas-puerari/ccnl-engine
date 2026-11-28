"""Hand oracle: Agrifondo and the C.A.C. of the Quadri e impiegati agricoli.

CCNL of 18 June 2024, art. 43: Agrifondo 1.2% from the employer and 1.2%
from the worker (on the TFR base the Agrifondo scheda names), and a
contributo contrattuale aggiuntivo of 10 EUR a month for every quadro and
impiegato until 31/12/2027, on 14 payments, part time in proportion
(ENPAIA-Agrifondo circular of 15 June 2022).  Art. 67, as ENPAIA collects
it: 1.72 EUR a month on 12 payments, 0.86 each from employer and worker.

Level 6, January 2026, new hire: TFR base 1217.23.
- Not enrolled: employer 10.00, INPS solidarity 10% = 1.00.
- Enrolled at 1.2%: employer 1217.23 x 1.2% = 14.60676 -> 14.61, plus
  10.00 = 24.61; worker 14.61.
- Part time 19.5 of 39 hours: 10.00 x 19.5 / 39 = 5.00.
- Tredicesima of December, twelve months accrued: 10.00 x 12 / 12 = 10.00.
- C.A.C.: 0.86 employer and 0.86 worker on the month, none on the 13th.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import CompetenceYearPlan, Employment, PayrollRun
from ccnl_engine.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    WeeklyHours,
)
from ccnl_engine.results import AccountKind
from tests.knowledge.ccnl_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.support import EMPLOYER, ENGINE, regular_period

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult

pytestmark = pytest.mark.legal_scenario

_CCNL = "impiegati-tecnici-agricoli"
_PARTIAL = f"{_CCNL}/contractual_fund_partial"


def _employment(
    pension: PensionFundEnrolment | NoPensionFund,
    weekly: WeeklyHours | None = None,
) -> Employment:
    return Employment(
        ccnl_id=_CCNL,
        level_code="6",
        seniority=new_hire(),
        pension_fund=pension,
        weekly_hours=weekly,
        full_time_weekly_hours=None if weekly is None else WeeklyHours(Decimal(39)),
        contract_type=Permanent(),
    )


def _january(
    pension: PensionFundEnrolment | NoPensionFund,
    weekly: WeeklyHours | None = None,
) -> PeriodResult:
    return regular_period(
        employment=_employment(pension, weekly), current_year=employment_only()
    )


def _entry(result: PeriodResult, account: str) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),
        Decimal(0),
    )


def _inputs(result: PeriodResult) -> dict[str, object]:
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    return {"reason": decision.reason_code, **decision.inputs}


def test_ten_euros_without_enrolment() -> None:
    """Not enrolled: the 10.00 of the nota a verbale, 1.00 of solidarity."""
    result = _january(NoPensionFund())
    inputs = _inputs(result)
    assert inputs["reason"] == "contractual_only"
    assert _entry(result, "pension_fund_employer") == Decimal("10.00")
    assert inputs["solidarity"] == Decimal("1.00")
    assert _PARTIAL not in {lim.id for lim in result.assurance.limitations}


def test_enrolled_pays_the_rates_and_the_ten_euros() -> None:
    """1217.23 x 1.2% = 14.61 each side; the employer adds 10.00: 24.61."""
    result = _january(
        PensionFundEnrolment("AGRIFONDO", Decimal("0.012"), tfr_to_fund=False)
    )
    assert _inputs(result)["contractual"] == Decimal("10.00")
    assert _entry(result, "pension_fund_employer") == Decimal("24.61")
    assert _entry(result, "pension_fund_employee") == Decimal("14.61")


def test_part_time_in_proportion() -> None:
    """19.5 of 39 hours: 10.00 x 19.5 / 39 = 5.00, no open limitation."""
    result = _january(NoPensionFund(), WeeklyHours(Decimal("19.5")))
    assert _entry(result, "pension_fund_employer") == Decimal("5.00")
    assert _PARTIAL not in {lim.id for lim in result.assurance.limitations}


def test_the_assistance_contribution_is_split_in_half() -> None:
    """The C.A.C. 0.86 each side, with the FIA twelfths of 520 and 100 a year.

    Employer 0.86 + 520 / 12 = 0.86 + 43.33 = 44.19; worker 0.86 + 100 / 12 =
    0.86 + 8.33 = 9.19.
    """
    result = _january(NoPensionFund())
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal("44.19")
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal("9.19")


def test_the_tredicesima_owes_the_ten_euros_not_the_assistance() -> None:
    """14 payments of 10.00; the C.A.C. is on 12 payments only."""
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=_employment(NoPensionFund()),
            employer=EMPLOYER,
            current_year=employment_only(),
        )
    )
    (thirteenth,) = [
        r
        for r in year.period_results
        if r.run is not None and r.run.run_kind == "thirteenth"
    ]
    (december,) = [
        r for r in year.period_results if r.run == PayrollRun.regular(2026, 12)
    ]
    assert _entry(thirteenth, "pension_fund_employer") == Decimal("10.00")
    assert _entry(thirteenth, AccountKind.BILATERAL_FUND_EMPLOYER) == 0
    assert _entry(december, "pension_fund_employer") == Decimal("10.00")
