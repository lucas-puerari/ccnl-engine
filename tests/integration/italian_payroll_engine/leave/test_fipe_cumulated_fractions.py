"""FIPE: the fractions of month of the year are cumulated for ferie and permits.

Art. 135 c. 9 (ferie) and art. 114 c. 13 (ROL and ex festività): the days of
the partial months are summed, one rateo for every thirty and one for a
residue of fifteen or more; c. 14: an unpaid absence accrues nothing.  Level
4, hired on 22 January and ended on 10 February 2026: ten days and ten days,
twenty in all, one rateo, 26/12 days of ferie, in both FIPE configurations.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.credit.rules import month_credit
from italian_payroll_engine.leave.accrual.models import MonthService
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    _employment,
    year,
)

_SLUGS = (
    "pubblici-esercizi-fipe-angem",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
)
_PERIOD = EmploymentPeriod(date(2026, 1, 22), date(2026, 2, 10))


@pytest.mark.parametrize(
    ("before", "served", "months", "after"),
    [(0, 14, 0, 14), (0, 15, 1, 15), (0, 30, 1, 30), (15, 30, 1, 45), (14, 1, 1, 15)],
)
def test_the_summed_days_credit_the_rateos_they_newly_reach(
    before: int, served: int, months: int, after: int
) -> None:
    """14 days give nothing, 15 one, 30 one, 45 two: the new ones each time."""
    service = MonthService(served=served, days=31)
    assert month_credit(MonthCredit.CUMULATED, service, before) == (
        Decimal(months),
        True,
        after,
    )


def test_a_whole_month_credits_one_and_keeps_the_sum() -> None:
    """A month served in full is a rateo of its own; the summed days stay."""
    assert month_credit(MonthCredit.CUMULATED, MonthService(31, 31), 10) == (
        Decimal(1),
        True,
        10,
    )


@pytest.mark.parametrize("slug", _SLUGS)
def test_two_fractions_make_one_rateo_of_ferie_and_permits(slug: str) -> None:
    """Twenty days in January and February: one rateo of each bucket, exact."""
    employment = _employment(slug, "4", WorkerCategory.IMPIEGATO, _PERIOD)
    result = PayrollEngine.bundled().calculate_competence_year(year(employment))
    leave = result.period_results[-1].closing_state.accrual.leave

    ferie = leave.balance(LeaveBucket.FERIE, 2026)
    assert (ferie.accrued_twelfths, ferie.fraction_days, ferie.exact) == (
        Decimal(26),
        20,
        True,
    )
    # The ROL of a new hire ramp in later (art. 114): only the days are summed.
    assert leave.balance(LeaveBucket.ROL, 2026).fraction_days == 20


@pytest.mark.parametrize("slug", _SLUGS)
def test_an_unpaid_absence_takes_its_days_out_of_the_sum(slug: str) -> None:
    """Six unpaid days in February leave fourteen: no rateo of permits."""
    employment = _employment(slug, "4", WorkerCategory.IMPIEGATO, _PERIOD)
    unpaid = AbsenceEvent(
        event_date=date(2026, 2, 2),
        end_date=date(2026, 2, 7),
        hours=Decimal(36),
        hourly_rate=Decimal(10),
        suspends_accrual=True,
        no_pay_due=True,
    )
    plan = year(employment, periods={2: replace(RESIDENT_ALGHERO, events=(unpaid,))})
    result = PayrollEngine.bundled().calculate_competence_year(plan)
    leave = result.period_results[-1].closing_state.accrual.leave

    rol = leave.balance(LeaveBucket.ROL, 2026)
    assert (rol.fraction_days, rol.accrued_twelfths) == (14, Decimal(0))
