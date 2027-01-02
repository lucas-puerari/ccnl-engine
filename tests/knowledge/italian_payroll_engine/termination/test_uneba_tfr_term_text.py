"""UNEBA art. 76: the term of the TFR and the interest past it.

CCNL UNEBA 2023-2025, PDF pp. 81-82: "Il pagamento del trattamento di fine
rapporto [...] deve avvenire entro tre mesi dalla data di cessazione del
servizio"; past them "l'interesse legale con decorrenza dal giorno
dell'effettiva cessazione del servizio".  Out on 31 March 2026 with 4,500 and
a stated rate of 2%: nothing up to 30 June, and on 1 July 92 days,
4,500 x 0.02 x 92 / 365 = 22.68.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.run.types import RunKind

_END = date(2026, 3, 31)


@pytest.mark.census("uneba-uneba")
@pytest.mark.parametrize(
    ("paid_on", "owed"),
    [(date(2026, 6, 30), "0"), (date(2026, 7, 1), "22.68")],
    ids=["within-three-months", "one-day-late"],
)
def test_interest_from_the_end_once_three_months_have_passed(
    paid_on: date, owed: str
) -> None:
    """The delay is counted from the end of the employment, not from the term."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun(run_kind=RunKind.TERMINATION, month=3, year=2026),
            payment_date=paid_on,
            employment=Employment(
                ccnl_id="uneba-uneba",
                level_code="4S",
                contract_type=Permanent(),
                tfr_treasury_fund=False,
                pension_fund=NoPensionFund(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), _END),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(
                    TerminationTFREvent(
                        _END,
                        amount=Decimal(4500),
                        separate_tax_rate=Decimal("0.23"),
                        official_rate=Decimal("0.02"),
                    ),
                )
            ),
        )
    )

    assert sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.entry_id.startswith("tfr_interest")
            and e.account is AccountKind.TFR_SETTLEMENT
        ),
        Decimal(0),
    ) == Decimal(owed)
