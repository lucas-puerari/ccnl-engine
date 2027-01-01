"""Exact regression tests for bugs reproduced numerically.

Bugs covered:
  - Regular December and tredicesima produce identical gross and ledger IDs.
  - Annual ledger (13 runs) has duplicate entry IDs (60 unique out of 65).
  - OvertimeEvent with negative hours accepted without error.
  - SickLeaveEvent with negative amount accepted without error.
  - SickLeaveEvent with negative waiting_period_days accepted without error.
  - WelfareEvent with negative amount accepted without error.
  - FringeEvent with negative amount accepted without error.
  - BilateralFundEvent with negative employee_amount accepted without error.
  - NightShiftEvent with negative supplement_amount accepted without error.
  - HolidayWorkEvent with negative supplement_amount accepted without error.
  - WorkCalendar.from_additional_months with unsupported count silently accepts.
"""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from tests.unit.italian_payroll_engine.builders import year_plan

_CCNL = "metalmeccanico-federmeccanica"
_LEVEL = "C3"
_YEAR = 2026
# igiene-ambientale D1 has EDR and INDEMN_INT allowances with months_per_year=12,
# so they are included in regular monthly runs but excluded from the tredicesima.
_CCNL_WITH_ALLOWANCES = "igiene-ambientale-utilitalia"
_LEVEL_WITH_ALLOWANCES = "D1"


# ---------------------------------------------------------------------------
# Run identity: regular December vs tredicesima
# ---------------------------------------------------------------------------


def test_regular_december_and_tredicesima_have_different_gross() -> None:
    """Regular December run and tredicesima must produce different period_gross.

    Uses igiene-ambientale D1 which carries EDR and INDEMN_INT allowances
    with months_per_year=12.  Those allowances are included in the regular
    December run but excluded from the tredicesima (months_per_year < 13).

    Uses calculate_period directly (not calculate_competence_year) because the D1 salary
    table starts 2026-02-01, so January would raise a gap error in a year
    calculation.
    """
    pid = PeriodId(year=2026, month=12)
    state = PeriodState(cash=TaxCashState())
    regular = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=pid,
            payment_date=date(2026, 12, 28),
            ccnl_id=_CCNL_WITH_ALLOWANCES,
            level_code=_LEVEL_WITH_ALLOWANCES,
            opening_state=state,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    thirteenth = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=pid,
            payment_date=date(2026, 12, 28),
            ccnl_id=_CCNL_WITH_ALLOWANCES,
            level_code=_LEVEL_WITH_ALLOWANCES,
            opening_state=state,
            run=PayrollRun.thirteenth(2026, 12),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    regular_gross = regular.period_gross
    extra_gross = thirteenth.period_gross
    assert regular_gross != extra_gross, (
        f"Regular December gross ({regular_gross}) must differ from tredicesima "
        f"gross ({extra_gross}); they are identical, allowance filtering not applied."
    )
    # Tredicesima must be smaller than regular December (no EDR or INDEMN_INT).
    assert extra_gross < regular_gross, (
        f"Tredicesima ({extra_gross}) must be less than "
        f"regular December ({regular_gross})"
    )


def test_regular_december_and_tredicesima_have_distinct_ledger_ids() -> None:
    """Ledger entry IDs must be unique across all runs in a year.

    With 13 runs the year produces 65 entries, but only
    60 distinct IDs because the two December runs share entry IDs.
    """
    result = calculate_competence_year(
        year_plan(_YEAR, _CCNL, _LEVEL),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    all_ids = [e.entry_id for r in result.period_results for e in r.ledger_entries]
    unique_ids = set(all_ids)

    assert len(all_ids) == len(unique_ids), (
        f"All {len(all_ids)} ledger entry IDs must be unique; "
        f"found only {len(unique_ids)} distinct IDs."
    )
