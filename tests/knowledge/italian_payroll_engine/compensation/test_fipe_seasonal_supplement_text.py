"""The supplement of the fixed-term pay in a seasonal Pubblici esercizi business.

CCNL Pubblici esercizi of 8 February 2018, art. 95 c. 1 (PDF p. 87): "il
personale dei Pubblici Esercizi avrà diritto alla retribuzione maggiorata del:
- 20 per cento per ingaggio fino ad un mese; - 15 per cento per ingaggio fino
a due mesi; - 8 per cento per ingaggio oltre i due mesi fino alla fine della
stagione."  Art. 89 c. 1 (p. 85): "Si considerano aziende di stagione quelle
che osservano, nel corso dell'anno, uno o più periodi di chiusura al
pubblico".

A level 4 hired on 1 July 2026, paga base EUR 1,692.69 from June 2026
(accordo integrativo of 26 June 2024, art. 161), paid in July:

- term 31 July, one month: 1,692.69 x 20% = 338.538, EUR 338.54;
- term 15 August, one month and 15 days, within two months: x 15% =
  253.9035, EUR 253.90;
- term 30 September, three months: x 8% = 135.4152, EUR 135.42;
- an ordinary business (the default) pays none;
- "Ferme restando le condizioni di miglior favore in atto per effetto degli
  Accordi Integrativi provinciali": a provincial rate of 25% on the one-month
  engagement, 1,692.69 x 25% = 423.1725, EUR 423.17.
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
from italian_payroll_engine.compensation.seasonal.rules import SEASONAL_SUPPLEMENT
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 7, 1)


def _supplement(
    term: date | None, options: dict[str, str], rate: Decimal | None = None
) -> Decimal | None:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(
                    renewals=0,
                    naspi_exclusion=NaspiExclusion.SEASONAL,
                    term_ends_on=term,
                ),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), options=options, seasonal_rate=rate
            ),
            facts=PeriodFacts(),
        )
    )
    amounts = [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]
    return amounts[0] if amounts else None


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("term", "options", "expected"),
    [
        (date(2026, 7, 31), {"seasonal_business": "seasonal"}, "338.54"),
        (date(2026, 8, 15), {"seasonal_business": "seasonal"}, "253.90"),
        (date(2026, 9, 30), {"seasonal_business": "seasonal"}, "135.42"),
        (date(2026, 9, 30), {}, None),
    ],
    ids=["one-month-20", "two-months-15", "season-8", "ordinary-business"],
)
def test_the_seasonal_fixed_term_pay_is_raised_by_the_engagement(
    term: date, options: dict[str, str], expected: str | None
) -> None:
    """Art. 95 c. 1: 20%, 15% or 8% of the pay by the length of the engagement."""
    paid = _supplement(term, options)

    assert paid == (None if expected is None else Decimal(expected))


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_an_unstated_term_of_a_seasonal_worker_is_a_missing_fact() -> None:
    """The band follows the agreed term, which the caller states."""
    with pytest.raises(MissingRequiredFactError, match="term_ends_on"):
        _supplement(None, {"seasonal_business": "seasonal"})


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_better_provincial_rate_takes_the_place_of_the_band() -> None:
    """25% stated by the employer over the 20% of one month."""
    paid = _supplement(
        date(2026, 7, 31), {"seasonal_business": "seasonal"}, Decimal("0.25")
    )

    assert paid == Decimal("423.17")
