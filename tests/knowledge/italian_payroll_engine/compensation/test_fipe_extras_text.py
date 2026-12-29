"""Pubblici esercizi, the hourly pay of the extra and surroga staff.

CCNL of 8 February 2018, art. 104 c. 1 (PDF p. 90): "speciali servizi, in
occasione dei quali è consentita l'assunzione diretta di manodopera per una
durata non superiore a tre giorni"; art. 164 c. 3 (PDF pp. 119-120): "In
mancanza della disciplina di cui al comma 1 [...] il compenso orario
omnicomprensivo lordo rapportato ad un servizio minimo di quattro ore", which
"è comprensivo degli effetti derivanti da tutti gli istituti economici
diretti ed indiretti [...] ivi compresi i ratei di tredicesima e
quattordicesima mensilità, nonché di trattamento di fine rapporto".  The
accordo integrativo of 26 June 2024 (p. 7) prints the rates in force.

Level 5 from June 2026: 15.93 an hour.

- Two services of 2 and 5 hours: (4 + 5) x 15.93 = 143.37.
- One service of 5 hours with a territorial 1.07 more: 5 x 17.00 = 85.00.
- Art. 164 c. 4 (p. 120): "Il personale extra assunto negli stabilimenti
  balneari [...] ha diritto alla retribuzione maggiorata del 20 per cento".
  Eight hours of a level 4: 8 x 16.74 x 1.20 = 160.704, EUR 160.70; five
  hours of a level 5 with 1.07 more: 5 x 17.00 x 1.20 = 102.00.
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem")

_CCNL = "pubblici-esercizi-fipe-angem"
_TWO_SERVICES = (Decimal(2), Decimal(5))


def _extra(
    services: tuple[Decimal, ...] = _TWO_SERVICES,
    *,
    elements: Decimal = Decimal(0),
    options: dict[str, str] | None = None,
    level: str = "5",
    subsector: str | None = None,
) -> PeriodResult:
    hours = ContributableHours(sum(services, Decimal(0)), services=services)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                contract_type=FixedTerm(renewals=0),
                employment_period=EmploymentPeriod(date(2026, 6, 1)),
                seniority=new_hire(2026),
                pension_fund=NoPensionFund(),
                roles=frozenset({"extra"}),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), options=options or {}, subsector=subsector
            ),
            facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="A005",
                ordinary_hours_worked=hours,
                hourly_pay_elements=elements,
            ),
        )
    )


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


@pytest.mark.parametrize(
    ("day", "rates"),
    [
        (date(2024, 6, 1), "15.60 14.84 14.21 14.04 13.13"),
        (date(2026, 5, 31), "16.17 15.39 14.74 14.55 13.62"),
        (date(2026, 6, 1), "16.74 15.93 15.26 15.07 14.10"),
        (date(2027, 6, 1), "17.17 16.34 15.65 15.45 14.46"),
        (date(2027, 12, 1), "17.75 16.89 16.17 15.97 14.94"),
    ],
    ids=["june-2024", "june-2025", "june-2026", "june-2027", "december-2027"],
)
def test_the_hourly_rates_of_the_extra_staff(day: date, rates: str) -> None:
    """The printed table of p. 7, levels 4, 5, 6s, 6 and 7."""
    hourly = load_ccnl(_CCNL).parameters.hourly_pay
    assert hourly is not None
    assert {(r.role, r.level): r.rate.value_at(day) for r in hourly.rates} == {
        ("extra", level): Decimal(rate)
        for level, rate in zip(("4", "5", "6s", "6", "7"), rates.split(), strict=True)
    }


def test_each_service_is_paid_at_least_four_hours() -> None:
    """(4 + 5) x 15.93 = 143.37, not 7 x 15.93 = 111.51."""
    assert _extra().period_gross == Decimal("143.37")


def test_a_territorial_rate_adds_to_the_national_one() -> None:
    """Art. 164 c. 1: 5 x (15.93 + 1.07) = 85.00."""
    result = _extra((Decimal(5),), elements=Decimal("1.07"))
    assert result.period_gross == Decimal("85.00")


def test_the_rate_pays_the_ratei_the_leave_and_the_tfr() -> None:
    """All-inclusive: no TFR, no extra month and no leave accrue on it."""
    result = _extra()
    assert _account(result, AccountKind.CASH_EARNINGS) == Decimal("143.37")
    assert _account(result, AccountKind.TFR_ACCRUAL) == 0
    assert result.extra_months == ()
    assert result.leave_balances == ()


def test_a_seasonal_business_adds_no_supplement_to_the_rate() -> None:
    """The supplement of art. 95 is one of the institutes the rate pays.

    It is not added and the agreed term it is measured on is not asked for.
    """
    seasonal = _extra(options={"seasonal_business": "seasonal"})
    assert seasonal.period_gross == Decimal("143.37")
    assert seasonal.period_net == _extra().period_net


@pytest.mark.parametrize(
    ("level", "hours", "elements", "subsector", "expected"),
    [
        ("4", 8, "0", "stabilimenti_balneari", "160.70"),
        ("5", 5, "1.07", "stabilimenti_balneari", "102.00"),
        ("4", 8, "0", "stabilimenti_balneari_terza_quarta_categoria", "160.70"),
        ("4", 8, "0", "alberghi_diurni", "133.92"),
    ],
    ids=["level-4", "elements", "low-category", "day-hotel"],
)
def test_the_extra_staff_of_the_balneari_is_paid_a_fifth_more(
    level: str, hours: int, elements: str, subsector: str, expected: str
) -> None:
    """Art. 164 c. 4: 20% on the rate and on what the caller adds to it."""
    result = _extra(
        (Decimal(hours),),
        elements=Decimal(elements),
        level=level,
        subsector=subsector,
    )

    assert result.period_gross == Decimal(expected)
