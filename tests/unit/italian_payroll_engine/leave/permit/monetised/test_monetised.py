"""Federmeccanica art. 5: the 8 PAR hours of the steel shift workers, in money.

"Per gli stessi lavoratori turnisti addetti al settore siderurgico, tale
permesso di 8 ore è monetizzato [...]; la monetizzazione è corrisposta
insieme alla tredicesima mensilità al valore retributivo sul quale la stessa
è computata" (CCNL 5 febbraio 2021, PDF p. 155).  The run paying the
thirteenth pays 8 hours over the divisor 173 of that thirteenth.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.agreement.validity.rules import (
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.extra_month.settlement.services import (
    ExtraMonthSettlement,
)
from italian_payroll_engine.leave.permit.monetised.services import (
    monetised_permit_payment,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_SLUG = "metalmeccanico-federmeccanica"


def test_a_ccnl_without_work_rules_monetises_nothing() -> None:
    """No permit, so no hours to pay."""
    ccnl = load_ccnl(_SLUG).model_copy(update={"work_rules": None})
    ctx = SimpleNamespace(contract=SimpleNamespace(ccnl=ccnl))

    result = monetised_permit_payment(cast("RunContext", ctx))

    assert result == ExtraMonthSettlement()


def test_without_monetised_hours_the_divisor_is_not_read() -> None:
    """A thirteenth of December 2026 whose divisor starts in 2027."""
    ccnl = load_ccnl("commercio-confcommercio")
    later = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2027, 1, 1), valid_until=None, value=Decimal(168)
            ),
        )
    )
    parameters = ccnl.parameters.model_copy(update={"hourly_divisor": later})
    ctx = SimpleNamespace(
        contract=SimpleNamespace(
            ccnl=ccnl.model_copy(update={"parameters": parameters}),
            tctx=SimpleNamespace(competence=date(2026, 12, 1)),
        ),
        run_kind=RunKind.THIRTEENTH,
        chain=MonthlyPayChain(base=Decimal(1700), seniority=Decimal(0), allowances=()),
        request=SimpleNamespace(
            employer=EmployerProfile(headcount=Headcount(50)), qualifying_shifts=None
        ),
    )

    result = monetised_permit_payment(cast("RunContext", ctx))

    assert result == ExtraMonthSettlement()
