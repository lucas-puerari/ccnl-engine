"""Ristorazione collettiva: the overtime rested at the end of the season.

CCNL of 8 February 2018, art. 127 (PDF p. 100): the overtime of "lavoratori
stagionali in aziende di stagione" may give "riposi compensativi di pari
durata alla scadenza del contratto a termine", which is extended; the ferie and
the two extra months then count "tanti ventiseiesimi di un dodicesimo [...]
per quante sono le giornate risultanti" (c. 3).  Art. 89 c. 1: a seasonal
business has "uno o più periodi di chiusura al pubblico" in the year.

Level 4 on a seasonal fixed term from 1 June to 30 September 2026:

- the engagement of four months raises the pay by 8% (art. 95 c. 1): 132.22 on
  1,652.69, 135.42 on 1,692.69;
- ten hours of overtime on 10 July: nothing when rested, else 1,784.91 / 172
  x 1.30 x 10 = 134.91; an ordinary business cannot rest them;
- three days of rest, to 3 October: 1,692.69 x 3 / 26 = 195.31 and 135.42 x
  3 / 26 = 15.63; the 13th on 4 months and 3/26, 1,828.11 / 12 x 4.11538 =
  626.95, the 14th from July on 3 and 3/26, 474.61.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, amount, run

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")

_HIRED = date(2026, 6, 1)
_SEASON = {
    "contract_type": FixedTerm(
        renewals=0,
        naspi_exclusion=NaspiExclusion.SEASONAL,
        term_ends_on=date(2026, 9, 30),
    )
}


def _july(*, banked: bool, business: str) -> Decimal:
    result = run(
        7,
        ccnl=CATERING,
        hired=_HIRED,
        events=(OvertimeEvent(date(2026, 7, 10), Decimal(10), banked=banked),),
        employment=_SEASON,
        employer={"options": {"seasonal_business": business}},
    )
    return amount(result, "_evt0")


@pytest.mark.parametrize(
    ("banked", "paid"), [(True, "0"), (False, "134.91")], ids=["rested", "paid"]
)
def test_the_rested_overtime_is_not_paid(*, banked: bool, paid: str) -> None:
    """The rest of equal length replaces the hours and their 30%."""
    assert _july(banked=banked, business="seasonal") == Decimal(paid)


def test_an_ordinary_business_pays_the_overtime() -> None:
    """Without a yearly closure there is no rest at the term."""
    with pytest.raises(MissingRuleError, match="the hours are to be paid"):
        _july(banked=True, business="ordinary")


def test_the_rest_extends_the_term_and_the_ratei() -> None:
    """Three days past the term, in 26ths of a month."""
    result = run(
        10,
        ccnl=CATERING,
        period=EmploymentPeriod(
            _HIRED, date(2026, 10, 3), TerminationCause.MUTUAL_AGREEMENT
        ),
        employment=_SEASON,
        employer={"options": {"seasonal_business": "seasonal"}},
    )
    paid = {
        kind: [i.amount for i in result.pay_items if i.kind == kind]
        for kind in (
            "base_salary_earning",
            "fixed_allowance_earning",
            "extra_month_earning",
        )
    }
    assert paid == {
        "base_salary_earning": [Decimal("195.31")],
        "fixed_allowance_earning": [Decimal("15.63")],
        "extra_month_earning": [Decimal("626.95"), Decimal("474.61")],
    }
