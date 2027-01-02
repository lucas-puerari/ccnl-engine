"""Servizi ambientali, arts. 27 and 31: what the extra months hold.

Testo consolidato of 9 December 2025, art. 27 c. 4 (p. 91, page image): the
retribuzione globale has "l'indennità integrativa [...] per 12 mensilità" and
"l'EDR [...] pari a euro 10,33 per 13 mensilità".  Art. 31 (p. 101): the 13th
is the retribuzione globale at 1 December "con esclusione dell'indennità
integrativa"; the 14th leaves out the EDR as well; a fraction of a month "almeno
pari a 15 giorni" is a whole month.

By hand, level C1 in 2026, base 2148.77, each item rounded to the cent:

- 13th: 2148.77 + 10.33 = 2159.10;
- hired on 16 June, 15 days of it, seven twelfths: 1253.45 + 6.03 = 1259.48;
- hired on 17 June, 14 days, six twelfths: 1074.39 + 5.17 = 1079.56;
- 14th: 2148.77.

Both months also hold the 14 shares of the quadri allowance (135.00, p. 63) and
of the ad personam of 9 December 2025 (153.32 at Q and 71.60 at A1, p. 69).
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
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_CCNL = "igiene-ambientale-utilitalia"
_LEVELS = [
    *("D2", "D2s", "D1", "D1s", "C2", "C2s", "C1", "C1s"),
    *("B2", "B2s", "B1", "B1s", "A2", "A2s", "A1", "Q"),
]
_FOR_FOURTEEN_MONTHS = {"Q": Decimal("288.32"), "A1": Decimal("71.60")}
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)
_FOURTEENTH = PayrollRun.fourteenth(2026, 7)


def _extra(level: str, run: PayrollRun, hired: date = date(2025, 7, 1)) -> Decimal:
    month = 12 if run is _THIRTEENTH else 7
    return (
        PayrollEngine
        .bundled()
        .calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, month, 15),
                employment=Employment(
                    ccnl_id=_CCNL,
                    level_code=level,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(hired),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EmployerProfile(headcount=Headcount(100)),
            )
        )
        .period_gross
    )


def _base(level: str, on: date) -> Decimal:
    entry = next(x for x in load_ccnl(_CCNL).levels if x.code == level)
    return entry.base_salary.value_at(on)


@pytest.mark.parametrize("level", _LEVELS)
@pytest.mark.census("igiene-ambientale-utilitalia")
def test_the_thirteenth_has_the_edr_and_not_the_integrativa(level: str) -> None:
    """Every level: the base of December and 10.33."""
    more = Decimal("10.33") + _FOR_FOURTEEN_MONTHS.get(level, 0)
    assert _extra(level, _THIRTEENTH) == _base(level, date(2026, 12, 1)) + more


@pytest.mark.parametrize("level", _LEVELS)
@pytest.mark.census("igiene-ambientale-utilitalia")
def test_the_fourteenth_has_neither(level: str) -> None:
    """Every level: the base of July alone."""
    assert _extra(level, _FOURTEENTH) == (
        _base(level, date(2026, 7, 1)) + _FOR_FOURTEEN_MONTHS.get(level, 0)
    )


@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        (date(2025, 7, 1), "2159.10"),
        (date(2026, 6, 16), "1259.48"),
        (date(2026, 6, 17), "1079.56"),
    ],
    ids=["whole-year", "fifteen-days", "fourteen-days"],
)
@pytest.mark.census("igiene-ambientale-utilitalia")
def test_the_thirteenth_accrues_by_months_of_fifteen_days(
    hired: date, amount: str
) -> None:
    """Level C1: twelve, seven and six twelfths."""
    assert _extra("C1", _THIRTEENTH, hired) == Decimal(amount)
