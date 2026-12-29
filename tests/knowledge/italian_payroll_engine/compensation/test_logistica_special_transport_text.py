"""Logistica art. 45: the substitute allowance of the special transports.

Testo unico of 25 September 2025 (PDF 99d743d09249), p. 61:

- c. 1: "Per i trasporti di carne, latte e generi di monopolio, nonché per i
  trasporti complementari e sussidiari dei trasporti ferroviari, se esercitati
  in forma esclusiva, non trova applicazione l'istituto degli accordi
  integrativi provinciali";
- c. 2: these firms "corrisponderanno una indennità sostitutiva nella misura
  del 9,80% del minimo contrattuale conglobato";
- dichiarazione a verbale: "sulla sola retribuzione tabellare".

In June 2026 the minimo is 1970.37 at 3rd Super and 1971.61 at C3: 9.80% is
193.0963 and 193.2178, so 193.10 and 193.22.  The EPA is not in the base: with
its 30.00 at 3rd Super it would be 196.04.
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
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
_LEVEL = {_STAFF: "3S", _TRAVEL: "C3"}
_DUE = {_STAFF: Decimal("193.10"), _TRAVEL: Decimal("193.22")}
_JUNE = PayrollRun.regular(2026, 6)
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)


def _run(
    ccnl: str,
    option: str,
    *,
    hired: date = date(2026, 1, 1),
    run: PayrollRun = _JUNE,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 16),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=_LEVEL[ccnl],
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                legacy_section_applicable=False,
                options={"equalisation_element": option},
            ),
        )
    )


def _more(
    ccnl: str,
    option: str,
    *,
    hired: date = date(2026, 1, 1),
    run: PayrollRun = _JUNE,
) -> Decimal:
    owed = _run(ccnl, option, hired=hired, run=run)
    plain = _run(ccnl, "not_due", hired=hired, run=run)
    return owed.period_gross - plain.period_gross


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@_BOTH
def test_a_special_transport_firm_owes_the_substitute_allowance(ccnl: str) -> None:
    """9.80% of the minimo alone, 193.10 and 193.22 in June."""
    assert _more(ccnl, "special_transport") == _DUE[ccnl]


@_BOTH
def test_the_allowance_is_in_the_thirteenth_month(ccnl: str) -> None:
    """Art. 18 c. 1 pays 'la retribuzione globale mensile': twelve twelfths."""
    assert _more(ccnl, "special_transport", run=_THIRTEENTH) == _DUE[ccnl]


@_BOTH
def test_the_increments_stay_out_of_its_base(ccnl: str) -> None:
    """In service since 2005, five increments of 24.79: the same amount."""
    more = _more(ccnl, "special_transport", hired=date(2005, 1, 1))

    assert more == _DUE[ccnl]


@_BOTH
def test_it_takes_the_place_of_the_equalisation_element(ccnl: str) -> None:
    """The 1.5% (30.01 and 30.32) is of the firms the agreements do cover."""
    one_and_a_half = {_STAFF: Decimal("30.01"), _TRAVEL: Decimal("30.32")}

    assert _more(ccnl, "no_agreement") == one_and_a_half[ccnl]
    assert _more(ccnl, "special_transport") == _DUE[ccnl]


@_BOTH
def test_it_is_in_the_tfr_base(ccnl: str) -> None:
    """In the place of the premi art. 37 c. 2 lists: the base grows by it."""
    owed, plain = (
        decision.inputs["base"]
        for option in ("special_transport", "not_due")
        for decision in _run(ccnl, option).decisions
        if decision.capability == "tfr"
    )

    assert isinstance(owed, Decimal)
    assert isinstance(plain, Decimal)
    assert owed - plain == _DUE[ccnl]
