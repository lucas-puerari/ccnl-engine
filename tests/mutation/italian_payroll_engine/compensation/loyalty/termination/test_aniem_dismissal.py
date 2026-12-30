"""Edilizia PMI Confapi Aniem Art. 65: twelfths of the premio on a dismissal.

'L'impiegato che, avendo già maturato il diritto al premio, venga licenziato
non per motivi disciplinari, ha diritto a tanti dodicesimi del premio stesso
quanti sono i mesi interi di servizio prestato dall'epoca della maturazione
del precedente premio.'  Level 7 impiegato hired 15 April 2000, dismissed 14
October 2026: five whole months since the April award.  The monthly pay is
minimo 2,175.96, contingenza 535.12 and EDR 10.33, 2,721.41: x 5 / 12 =
1,133.92.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("edilizia-pmi-confapi-aniem")


def _run(*, disciplinary: bool) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(2026, 10),
            payment_date=date(2026, 10, 27),
            ccnl_id="edilizia-pmi-confapi-aniem",
            level_code="7",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            employment_period=EmploymentPeriod(
                started_on=date(2000, 4, 15),
                ended_on=date(2026, 10, 14),
                ended_by=TerminationCause.DISMISSAL,
                disciplinary_dismissal=disciplinary,
            ),
            run=PayrollRun(run_kind=RunKind.TERMINATION, year=2026, month=10),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


@pytest.mark.parametrize(
    ("disciplinary", "awards"),
    [(False, [Decimal("1133.92")]), (True, [])],
    ids=["dismissal", "disciplinary"],
)
def test_a_dismissal_pays_the_whole_months_since_the_award(
    disciplinary: bool, awards: list[Decimal]
) -> None:
    """Five twelfths of 2,721.41; nothing on a disciplinary dismissal."""
    result = _run(disciplinary=disciplinary)

    assert [
        i.amount for i in result.pay_items if i.kind == "loyalty_premium_earning"
    ] == awards
