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

Art. 42, FIA: every quadro and impiegato is enrolled unless waiving in
writing; 520 a year from the employer and 100 from the worker, paid in two
equal instalments by 10 January and 30 June: 260 and 50 in January and
June, nothing in the other months. The employer owes 260.00 x 10% = 26.00
in INPS solidarity on each FIA instalment, not on the C.A.C.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import CompetenceYearPlan, Employment, PayrollRun
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
    Permanent,
    TerminationCause,
    WeeklyHours,
)
from italian_payroll_engine.results import AccountKind
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import (
    EMPLOYER,
    ENGINE,
    regular_period,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.legal_scenario

_CCNL = "impiegati-tecnici-agricoli"
_PARTIAL = f"{_CCNL}/contractual_fund_partial"
_FIA = frozenset({"fia_sanitario"})


def _employment(
    pension: PensionFundEnrolment | NoPensionFund,
    weekly: WeeklyHours | None = None,
    funds: frozenset[str] | None = _FIA,
) -> Employment:
    return Employment(
        ccnl_id=_CCNL,
        level_code="6",
        seniority=new_hire(),
        pension_fund=pension,
        weekly_hours=weekly,
        full_time_weekly_hours=None if weekly is None else WeeklyHours(Decimal(39)),
        contract_type=Permanent(),
        fund_opt_ins=funds,
    )


def _january(
    pension: PensionFundEnrolment | NoPensionFund,
    weekly: WeeklyHours | None = None,
    funds: frozenset[str] | None = _FIA,
    month: int = 1,
) -> PeriodResult:
    return regular_period(
        employment=_employment(pension, weekly, funds),
        current_year=employment_only(),
        month=month,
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


@pytest.mark.census("impiegati-tecnici-agricoli")
def test_ten_euros_without_enrolment() -> None:
    """Not enrolled: the 10.00 of the nota a verbale, 1.00 of solidarity."""
    result = _january(NoPensionFund())
    inputs = _inputs(result)
    assert inputs["reason"] == "contractual_only"
    assert _entry(result, "pension_fund_employer") == Decimal("10.00")
    assert inputs["solidarity"] == Decimal("1.00")
    assert _PARTIAL not in {lim.id for lim in result.assurance.limitations}


@pytest.mark.census("impiegati-tecnici-agricoli")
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
    """The C.A.C. 0.86 each side, with the January FIA instalment.

    Employer 0.86 + 520 / 2 = 260.86; worker 0.86 + 100 / 2 = 50.86.
    The FIA instalment adds 260.00 x 10% = 26.00, so the employer cost
    is 1913.76 + 26.00 = 1939.76. Worker net stays 1086.53.
    """
    result = _january(NoPensionFund())
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal("260.86")
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal("50.86")
    assert {
        item.item_id: item.amount
        for item in result.pay_items
        if item.item_id.startswith(("fia_sanitario", "cac"))
        and item.item_id.endswith("_solidarity")
    } == {"fia_sanitario_2026-01-regular_solidarity": Decimal("26.00")}
    assert result.period_employer_cost == Decimal("1939.76")
    assert result.period_net == Decimal("1086.53")


@pytest.mark.census("impiegati-tecnici-agricoli")
@pytest.mark.parametrize(
    ("month", "employer", "worker"),
    [
        (2, "0.86", "0.86"),
        (6, "260.86", "50.86"),
    ],
)
def test_the_fia_is_charged_in_january_and_june(
    month: int, employer: str, worker: str
) -> None:
    """February owes the C.A.C. only; June the second instalment."""
    result = _january(NoPensionFund(), month=month)
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal(employer)
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal(worker)


def test_a_written_waiver_leaves_the_fia() -> None:
    """The worker who waived the FIA owes it nothing, nor does the employer."""
    result = _january(NoPensionFund(), funds=frozenset())
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal("0.86")
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal("0.86")
    assert not [b for b in result.assurance.blockers if "fund_opt_ins" in str(b)]


def test_an_unstated_waiver_is_a_missing_fact() -> None:
    """Not knowing whether the worker waived the FIA blocks the run."""
    result = _january(NoPensionFund(), funds=None)
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal("0.86")
    assert [b for b in result.assurance.blockers if "fund_opt_ins" in str(b)]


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


_PARTIAL_YEAR = f"{_CCNL}/health_fund_partial_year"


_RESIGNS = TerminationCause.RESIGNATION
_DISMISSED = TerminationCause.DISMISSAL


@pytest.mark.parametrize(
    ("period", "concerned"),
    [
        (EmploymentPeriod(date(2025, 3, 1)), False),
        (EmploymentPeriod(date(2026, 3, 2)), False),
        (EmploymentPeriod(date(2025, 3, 1), date(2026, 9, 30), _DISMISSED), False),
        (EmploymentPeriod(date(2025, 3, 1), date(2026, 9, 30), _RESIGNS), False),
    ],
    ids=["whole_year", "hired_in_march", "dismissed", "resigns"],
)
def test_no_end_in_the_year_reports_the_fia_residual(
    period: EmploymentPeriod,
    concerned: bool,
) -> None:
    """A resignation keeps the instalments charged (maintainer decision 2026-12-05)."""
    employment = replace(_employment(NoPensionFund()), employment_period=period)
    month = 9 if period.ended_on else 6
    result = regular_period(
        employment=employment, current_year=employment_only(), month=month
    )
    ids = {lim.id for lim in result.assurance.limitations}
    assert (_PARTIAL_YEAR in ids) is concerned


@pytest.mark.parametrize(
    ("period", "month", "employer", "worker"),
    [
        (EmploymentPeriod(date(2026, 3, 2)), 3, "390.86", "75.86"),
        (EmploymentPeriod(date(2026, 3, 2)), 6, "0.86", "0.86"),
        (EmploymentPeriod(date(2026, 1, 5)), 1, "260.86", "50.86"),
        (
            EmploymentPeriod(date(2025, 3, 1), date(2026, 3, 31), _DISMISSED),
            3,
            "260.86",
            "50.86",
        ),
        (
            EmploymentPeriod(date(2025, 3, 1), date(2026, 6, 30), _DISMISSED),
            6,
            "260.86",
            "50.86",
        ),
        (
            EmploymentPeriod(date(2025, 3, 1), date(2026, 3, 31), _RESIGNS),
            3,
            "0.86",
            "0.86",
        ),
    ],
    ids=[
        "hired_march",
        "hired_march_june",
        "hired_by_10_january",
        "dismissed_march",
        "dismissed_june",
        "resigns_march",
    ],
)
def test_the_fia_in_a_year_served_in_part(
    period: EmploymentPeriod, month: int, employer: str, worker: str
) -> None:
    """FIA reg. 2025 arts. 6, 11, 15, with the C.A.C. 0.86 each side.

    Hired 2 March: 9 twelfths of 520 and 100 (April to December), 390.00 and
    75.00, in March, no June instalment.  Hired by 10 January: the January
    instalment.  Dismissed in March: the June instalment, 260 and 50, with
    the March pay; in June: only its own instalment.  Resigning: nothing more.
    """
    employment = replace(_employment(NoPensionFund()), employment_period=period)
    result = regular_period(
        employment=employment, current_year=employment_only(), month=month
    )
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal(employer)
    assert _entry(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal(worker)
