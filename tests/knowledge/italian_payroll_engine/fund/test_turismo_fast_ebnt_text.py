"""Federalberghi 2024 renewal a84052fc9e30, arts. 23 and 163.

Art. 23, p. 13: "la quota contrattuale di servizio ... è fissata nella
misura globale dello 0,40 per cento di paga base, per quattordici mensilità,
di cui lo 0,20 per cento a carico del datore di lavoro e lo 0,20 per cento
a carico del lavoratore"; non-payment owes "0,60% della paga base"
(scan, OCR corrected). Thus .002 + .002 = .004; alternative .006.
Art. 163, p. 47: "A decorrere dal 1° luglio 2014, tale quota è pari a
euro 15,00 ... a carico del datore di lavoro"; in 2026 FAST is 10 + 2 =
12 EUR monthly, from July 2027 13 + 2 = 15 EUR (scan, OCR corrected).
Art. 163(10), p. 48: "un elemento distinto della retribuzione, non
assorbibile, pari a 14,00 euro lordi" for fourteen months
(scan, OCR corrected).
Art. 144, p. 48: QUAS annual employer share for 2026 is 380 EUR
(scan, OCR corrected).
Art. 199 c. 1, p. 57 (page image): the renewal "decorre dal 1° luglio 2024"
where it sets no other date, and arts. 23 c. 3 and 163 c. 10 set none.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.models import ContractualFund

_FUNDS = load_ccnl("turismo-federalberghi").parameters.health_funds


def _fund(code: str) -> ContractualFund:
    return next(f for f in _FUNDS if f.code == code)


@pytest.mark.census("turismo-federalberghi")
def test_ebnt_nonpayment_owes_060_percent_edr() -> None:
    """An employer omitting EBNT pays a non-absorbable 0.60% EDR for 14 months."""
    fund = _fund("ebnt")
    if fund.alternative is None:
        pytest.fail("missing EBNT alternative")
    rate = fund.alternative.rate
    if rate is None:
        pytest.fail("missing EBNT alternative rate")
    assert rate.value_at(date(2026, 6, 1)) == Decimal(".006")
    assert rate.periods[0].valid_from == date(2024, 7, 1)
    assert fund.alternative_extra_months
    assert fund.alternative_tfr


@pytest.mark.census("turismo-federalberghi")
def test_ebnt_is_split_020_percent_each() -> None:
    """EBNT costs 0.20% of base pay each for employer and employee."""
    fund = _fund("ebnt")
    if fund.employer is None or fund.employee is None:
        pytest.fail("missing EBNT share")
    employer, employee = fund.employer.rate, fund.employee.rate
    if employer is None or employee is None:
        pytest.fail("missing EBNT rates")
    assert employer.value_at(date(2026, 6, 1)) == Decimal(".002")
    assert employee.value_at(date(2026, 6, 1)) == Decimal(".002")
    assert fund.extra_months


@pytest.mark.census("turismo-federalberghi")
def test_fast_nonpayment_owes_14_euros_per_month() -> None:
    """Failure to contribute to FAST owes 14 EUR gross for 14 months."""
    fund = _fund("fast")
    if fund.alternative is None:
        pytest.fail("missing FAST alternative")
    monthly = fund.alternative.monthly
    if monthly is None:
        pytest.fail("missing FAST alternative")
    assert monthly.value_at(date(2026, 6, 1)) == Decimal(14)
    assert monthly.periods[0].valid_from == date(2024, 7, 1)
    assert fund.alternative_extra_months
    assert fund.alternative_tfr


@pytest.mark.census("turismo-federalberghi")
def test_fast_monthly_shares_and_15_euro_enrolment() -> None:
    """FAST takes 10 + 2 EUR monthly in 2026 and a 15 EUR employer entry fee."""
    fund = _fund("fast")
    if fund.employer is None or fund.employee is None:
        pytest.fail("missing FAST share")
    employer, employee, fee = (
        fund.employer.monthly,
        fund.employee.monthly,
        fund.enrolment_fee,
    )
    if employer is None or employee is None or fee is None:
        pytest.fail("missing FAST contributions or enrolment fee")
    assert employer.value_at(date(2026, 6, 1)) == Decimal(10)
    assert employer.value_at(date(2027, 7, 1)) == Decimal(13)
    assert employee.value_at(date(2026, 6, 1)) == Decimal(2)
    assert fee.employer.value_at(date(2026, 6, 1)) == Decimal("15.00")
    assert fee.employer.value_at(date(2014, 7, 1)) == Decimal("15.00")


@pytest.mark.census("turismo-federalberghi")
def test_quas_employer_annual_share_is_380_euros() -> None:
    """The quadro QUAS employer share is 380 EUR annually in 2026."""
    share = _fund("quas").employer
    annual = None if share is None else share.annual
    if annual is None:
        pytest.fail("missing QUAS annual contribution")
    assert annual.value_at(date(2026, 1, 1)) == Decimal(380)
