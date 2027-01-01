"""The lavoro supplementare of the Studi professionali (Art. 42 c. 3).

"Le ore di lavoro supplementare verranno retribuite con la quota oraria
della retribuzione di fatto e la maggiorazione forfetaria convenzionalmente
determinata nella misura del 40%".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeKind

_SUPPL = OvertimeKind.SUPPLEMENTARY


def _tfr(events: tuple[OvertimeEvent, ...]) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="studi-professionali-confprofessioni",
            level_code="4",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )


def test_the_supplementary_pay_stays_out_of_the_tfr_base() -> None:
    """Art. 42 c. 4: no deferred pay, 'compreso il Trattamento di fine rapporto'.

    The accrual only falls by the 0.50% withheld on the larger INPS base.
    """
    plain = _tfr(())
    with_hours = _tfr((OvertimeEvent(date(2026, 3, 10), Decimal(4), kind=_SUPPL),))

    assert with_hours <= plain
