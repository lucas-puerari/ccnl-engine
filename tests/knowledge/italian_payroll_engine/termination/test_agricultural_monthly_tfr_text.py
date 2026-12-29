"""Operai agricoli e florovivaisti: the TFR paid with the month.

Renewal of 28 May 2026, art. 58 (PDF p. 35): "Agli operai agricoli a tempo
determinato che svolgono attività di carattere stagionale, il TFR può essere
corrisposto congiuntamente alla retribuzione mensile come previsto dall'allegato n. 14
e dalla relativa norma di interpretazione autentica" (p. 64).

It is taxed as an advance: art. 19 c. 4 TUIR, the rate on the TFR accrued, "salvo
conguaglio all'atto della liquidazione definitiva"; no deduction is due on it
(Agenzia delle Entrate circ. 29/E of 20 March 2001, par. 1.1.5).  INPS message 1493
of 5 May 2026, par. 2.2: no quota goes to the Fondo di Tesoreria.

Area 2, 100 hours a month from 1 March 2026: 8.63% of 787.13 is 67.93 a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import TerminationTFREvent, TfrAdvanceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    agri_run,
    otd_run,
    posted,
)

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_SEASONAL = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL)
_HIRED, _END = date(2026, 3, 1), date(2026, 5, 31)


def _month(
    month: int, last: int, opening: PeriodState | None = None
) -> tuple[PeriodResult, list[Decimal]]:
    """Return the run of a month that pays its TFR and its separate tax entries.

    Returns:
        The run, closed by the end of the employment in May, and the amounts.
    """
    day = date(2026, month, last)
    ends = day == _END
    events = (TfrAdvanceEvent(day), *((TerminationTFREvent(day),) if ends else ()))
    result = otd_run(
        "100",
        *events,
        month=month,
        contract_type=_SEASONAL,
        employment_period=EmploymentPeriod(_HIRED, _END if ends else None),
        opening=opening,
    )
    return result, _ledger(result, AccountKind.SEPARATE_TAX)


def _ledger(result: PeriodResult, account: AccountKind) -> list[Decimal]:
    return [e.amount for e in result.ledger_entries if e.account is account]


def test_the_tfr_of_the_month_is_paid_and_taxed() -> None:
    """67.93, 23% of it withheld, 15.62: 52.31 more in the net of March."""
    plain = otd_run(
        "100", contract_type=_SEASONAL, employment_period=EmploymentPeriod(_HIRED)
    )
    result, tax = _month(3, 31)

    assert posted(result)["evt0"] == posted(result)["tfr"] == D("67.93")
    assert tax == [D("15.62")]
    assert result.period_net - plain.period_net == D("52.31")
    assert posted(result)["inps_employee"] == posted(plain)["inps_employee"]
    assert not [i for i in result.issues if i.code.startswith("tfr")]


def test_the_end_gives_the_deductions_back() -> None:
    """Three months, 203.79 of TFR and 46.87 withheld: the last run refunds it all.

    The tax of the whole is 23%, 46.87, less 15.49 of art. 19 c. 1-ter (61.97 x 3 /
    12) and 67.77 of D.M. 20 March 2008: nothing is due.
    """
    march, _ = _month(3, 31)
    april, _ = _month(4, 30, march.closing_state)
    may, tax = _month(5, 31, april.closing_state)

    assert (posted(may)["evt0"], posted(may)["evt1"]) == (D("67.93"), D(0))
    assert tax == [D("15.62"), D("-46.87")]
    (year,) = may.closing_state.accrual.tfr_quotas
    assert year.amount == sum(a.amount for a in year.advances) == D("203.79")


def test_no_quota_to_the_fondo_di_tesoreria() -> None:
    """A firm that pays the Fondo pays it nothing for the month it anticipates."""
    paid = otd_run(
        "100",
        TfrAdvanceEvent(date(2026, 3, 31)),
        contract_type=_SEASONAL,
        employment_period=EmploymentPeriod(_HIRED),
        tfr_treasury_fund=True,
    )

    assert _ledger(paid, AccountKind.TFR_TREASURY_FUND) == []
    assert _ledger(paid, AccountKind.TFR_ACCRUAL) == [D("67.93")]


def test_a_contract_not_stated_seasonal_has_a_notice() -> None:
    """The clause is of the "attività di carattere stagionale"."""
    result = otd_run(
        "100",
        TfrAdvanceEvent(date(2026, 3, 31)),
        employment_period=EmploymentPeriod(_HIRED),
    )
    (notice,) = (i for i in result.issues if i.code == "tfr_monthly_seasonal_only")

    assert posted(result)["evt0"] == D("67.93")
    assert not notice.blocks


def test_a_permanent_worker_has_no_monthly_tfr() -> None:
    """Art. 58 gives it to the operai a tempo determinato alone."""
    with pytest.raises(InvalidInputError, match="fixed-term"):
        agri_run(TfrAdvanceEvent(date(2026, 3, 31)))
