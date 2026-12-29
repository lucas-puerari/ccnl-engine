"""Logistica arts. 51 and 52: Sanilog and Ebilog (pp. 64-65, page images).

- Art. 51 c. 2: "tutti i lavoratori non in prova [...] in dipendenza di un
  rapporto di lavoro a tempo indeterminato ivi compreso l'apprendistato";
  c. 3 and 5: 150 EUR a year from the employer alone, with the 10% INPS
  solidarity contribution;
- art. 51 c. 2 and art. 52 c. 2 leave out the workers "in prova": no share
  for a month within the probation;
- art. 52 c. 2: 2 EUR a month from the employer, raised by 1.5 from 1
  January 2022, and 0.50 from the worker, on 12 months; c. 3: an employer
  outside the system pays the worker an EAR of 8 EUR a month on 12 months.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
_DAY = date(2026, 6, 1)


def _fund(ccnl: str, code: str) -> ContractualFund:
    return next(f for f in load_ccnl(ccnl).parameters.health_funds if f.code == code)


@_BOTH
def test_sanilog_is_150_a_year_from_the_employer(ccnl: str) -> None:
    """Art. 51 c. 3 and 5: the employer alone, plus 10% to INPS."""
    sanilog = _fund(ccnl, "sanilog")
    assert sanilog.employer is not None
    assert sanilog.employer.annual is not None
    assert sanilog.employer.annual.value_at(_DAY) == Decimal(150)
    assert sanilog.employee is None
    assert sanilog.solidarity_rate == Decimal("0.1")
    assert (sanilog.permanent_only, sanilog.apprentices_permanent) == (True, True)
    assert sanilog.excludes_probation is True


@pytest.mark.parametrize(
    ("ccnl", "level", "contract"),
    [
        (_STAFF, "3", Permanent()),
        (_TRAVEL, "C3", Permanent()),
        (_TRAVEL, "C3", Apprentice(months_elapsed=14)),
    ],
    ids=[f"{_STAFF}-permanent", f"{_TRAVEL}-permanent", f"{_TRAVEL}-apprentice"],
)
def test_sanilog_charges_a_twelfth_a_month(
    ccnl: str, level: str, contract: Permanent | Apprentice
) -> None:
    """12.50 a month and 1.25 of solidarity, the apprentice included."""
    assert _sanilog(ccnl, level, contract) == {
        "er": Decimal("12.50"),
        "solidarity": Decimal("1.25"),
    }


@pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
def test_no_sanilog_in_the_probation(ccnl: str) -> None:
    """Hired on 2 March with a probation to 31 March: no share for March."""
    level = "3" if ccnl == _STAFF else "C3"
    assert _sanilog(ccnl, level, Permanent(), date(2026, 3, 31)) == {}


def _sanilog(
    ccnl: str,
    level: str,
    contract: Permanent | Apprentice,
    probation_until: date | None = None,
) -> dict[str, Decimal]:
    hired = date(2025, 1, 1) if probation_until is None else date(2026, 3, 2)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                roles=frozenset(),
                level_code=level,
                contract_type=contract,
                employment_period=EmploymentPeriod(
                    hired, None, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("sanilog_")
    }


@_BOTH
def test_ebilog_and_its_ear(ccnl: str) -> None:
    """Art. 52 c. 2-3: 3.50 and 0.50 a month, or an EAR of 8, on 12 months."""
    ebilog = _fund(ccnl, "ebilog")
    assert ebilog.employer is not None
    assert ebilog.employee is not None
    assert ebilog.alternative is not None
    assert ebilog.employer.monthly is not None
    assert ebilog.employee.monthly is not None
    assert ebilog.alternative.monthly is not None
    assert ebilog.employer.monthly.value_at(_DAY) == Decimal("3.50")
    assert ebilog.employee.monthly.value_at(_DAY) == Decimal("0.50")
    assert ebilog.alternative.monthly.value_at(_DAY) == Decimal(8)
    assert (ebilog.extra_months, ebilog.alternative_extra_months) == (False, False)
    assert ebilog.excludes_probation is True
