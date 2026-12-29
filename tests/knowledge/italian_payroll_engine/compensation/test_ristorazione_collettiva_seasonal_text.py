"""The supplement of the seasonal fixed terms in the collective catering.

CCNL Pubblici esercizi, Ristorazione collettiva of 8 February 2018, art. 95 c.
1 (PDF p. 87): "il personale dei Pubblici Esercizi avrà diritto alla
retribuzione maggiorata del: - 20 per cento per ingaggio fino ad un mese; - 15
per cento per ingaggio fino a due mesi; - 8 per cento per ingaggio oltre i due
mesi fino alla fine della stagione."

Declared reading, the more favourable to the worker: the collective catering
owes it too.  The same words are art. 293 of the CCNL Turismo of 20 February
2010 (PDF p. 218), whose art. 1 c. 1 lists the "aziende per la ristorazione
collettiva in appalto" among the "AZIENDE PUBBLICI ESERCIZI" (PDF p. 44), and
art. 11 c. 6 of 2018 keeps art. 95 for "le aziende stagionali" without
distinction.

A level 4 hired on 1 September 2026, EUR 1,692.69, in a seasonal business:

- term 30 September, one month: x 20% = 338.538, EUR 338.54;
- term 31 October, two months: x 15% = 253.9035, EUR 253.90;
- term 30 November, three months: x 8% = 135.4152, EUR 135.42;
- a business open all year, or a permanent worker, has none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.seasonal.rules import SEASONAL_SUPPLEMENT
from italian_payroll_engine.inputs import FixedTerm, NaspiExclusion, Permanent
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, run

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")

_SEASONAL = {"options": {"seasonal_business": "seasonal"}}


def _season(term: date) -> FixedTerm:
    return FixedTerm(
        renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=term
    )


@pytest.mark.parametrize(
    ("contract", "employer", "expected"),
    [
        (_season(date(2026, 9, 30)), _SEASONAL, ["338.54"]),
        (_season(date(2026, 10, 31)), _SEASONAL, ["253.90"]),
        (_season(date(2026, 11, 30)), _SEASONAL, ["135.42"]),
        (_season(date(2026, 11, 30)), {}, []),
        (Permanent(), _SEASONAL, []),
    ],
    ids=["one-month", "two-months", "season", "open-all-year", "permanent"],
)
def test_the_seasonal_pay_is_raised_by_the_engagement(
    contract: FixedTerm | Permanent,
    employer: dict[str, dict[str, str]],
    expected: list[str],
) -> None:
    """Art. 95 c. 1: 20%, 15% or 8% of the pay by the length of the engagement."""
    result = run(
        9,
        ccnl=CATERING,
        hired=date(2026, 9, 1),
        employment={"contract_type": contract},
        employer=employer,
    )

    paid = [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]
    assert paid == [Decimal(e) for e in expected]
