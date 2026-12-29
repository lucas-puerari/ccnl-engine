"""The guarantee element of November 2027 and the seasonal businesses.

Turismo Federalberghi, renewal of 5 July 2024 (page image, p. 9), art. 11
c. 8: "Salvo diverse intese locali o aziendali, per le aziende stagionali
continuano a trovare applicazione le norme di cui agli articoli [...]
(articoli 209 e 260 del CCNL Turismo 20 febbraio 2010), con conseguente
inapplicabilità delle disposizioni inerenti il premio di risultato."
Pubblici esercizi FIPE, text of 8 February 2018 (page image, PDF p. 27),
art. 11 c. 6: the same words for "le norme di cui all'articolo 95", which
art. 240 c. 3 does not give the stabilimenti balneari.

The element stands in for the premio di risultato not agreed: level 4, a
whole 2026, 140 in an ordinary business and nothing in a seasonal one,
unless it states the agreement that settles it.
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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts

_HIRED = date(2025, 1, 1)
_SEASONAL = {"seasonal_business": "seasonal"}


def _bonus(
    ccnl_id: str, options: dict[str, str], subsector: str | None
) -> list[Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 11),
            payment_date=date(2027, 11, 27),
            prior_year=PriorYearTaxFacts(
                unpaid_absence_days=0, pay_above_ccnl=Decimal(0)
            ),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                second_level_premium=False,
                second_level_elements=(),
                options=options,
                subsector=subsector,
            ),
        )
    )
    return [i.amount for i in result.pay_items if i.kind == "bonus_earning"]


@pytest.mark.parametrize(
    ("ccnl_id", "options", "subsector", "paid"),
    [
        ("turismo-federalberghi", {}, None, ["140.00"]),
        ("turismo-federalberghi", _SEASONAL, None, []),
        (
            "turismo-federalberghi",
            _SEASONAL | {"guarantee_element": "cash"},
            None,
            ["140.00"],
        ),
        ("turismo-federalberghi-alberghi-minori", _SEASONAL, None, []),
        ("pubblici-esercizi-fipe-angem", _SEASONAL, None, []),
        (
            "pubblici-esercizi-fipe-angem",
            _SEASONAL,
            "stabilimenti_balneari",
            ["140.00"],
        ),
    ],
    ids=[
        "turismo-federalberghi-ordinary",
        "turismo-federalberghi-seasonal",
        "turismo-federalberghi-seasonal-by-agreement",
        "turismo-federalberghi-alberghi-minori-seasonal",
        "pubblici-esercizi-fipe-angem-seasonal",
        "pubblici-esercizi-fipe-angem-beach",
    ],
)
def test_a_seasonal_business_does_not_owe_it(
    ccnl_id: str, options: dict[str, str], subsector: str | None, paid: list[str]
) -> None:
    """Level 4 with the whole of 2026 worked."""
    assert _bonus(ccnl_id, options, subsector) == [Decimal(a) for a in paid]
