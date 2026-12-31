"""Higher duties paid with the IPO of the higher level, for their days.

- Ceramica art. 27 (higher category): "un importo pari alla differenza
  intercorrente tra il totale di minimo ed IPO della categoria di
  appartenenza ed il totale di minimo ed IPO della categoria superiore";
- Ceramica art. 29 and Chimica art. 5 punto 4 (higher position within the
  category, as a substitution or for at most four and three months): "il
  riconoscimento della differenza fra le relative indennità di posizione
  organizzativa per il periodo della loro effettuazione".
Ceramica pays the minimo as the base salary and the IPO as an allowance of
the position; Chimica pays minimo and IPO together as the base salary, the
minimo being the same within the category.  A month split by level pays
both at the higher level for the days of the higher duties: the difference
each clause sets.

March 2026, higher duties from the 10th to the 20th; each stretch is rounded
to the cent. Ceramica Art. 66 (pp. 76-77) follows scheduled hours rather than
26 nominal days. The three stretches hold 6, 9 and 7 of the 22 weekdays,
all eight hours; the monthly shares sum to one:
- D2 to C2: base 511.39 + 851.93 + 596.62 = 1959.94; IPO 60.13 and 67.18,
  16.40 + 27.48 + 19.13 = 63.01;
- D2 to D1: base 1875.08 throughout; IPO 60.13 and 154.67, 16.40 + 63.27 +
  19.13 = 98.80.
Chimica at 1/22 of the weekdays (6, 9 and 7): D2 to D1, base with the IPO
614.94 + 965.56 + 717.43 = 2297.93.  The elemento perequativo of 31.00 is
the same on both levels, so the month keeps it whole: split by 6/22, 9/22
and 7/22 and rounded apart it would be 8.45 + 12.68 + 9.86 = 30.99.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.pay_item.models import (
    BaseSalaryEarning,
    FixedAllowanceEarning,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_CERAMICA = "ceramica-industria-confindustria"
_CHIMICA = "chimica-farmaceutica-federchimica"


def _pay(
    ccnl_id: str, level: str, segments: tuple[MonthSegment, ...] = ()
) -> dict[str, Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl_id,
            level_code=level,
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            month_segments=segments,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return {
        "BASE" if isinstance(i, BaseSalaryEarning) else i.allowance_code: i.amount
        for i in result.pay_items
        if isinstance(i, (BaseSalaryEarning, FixedAllowanceEarning))
    }


@pytest.mark.parametrize(
    ("ccnl_id", "lower", "higher", "base", "ipo"),
    [
        (
            _CERAMICA,
            "D2",
            "C2",
            ("1875.08", "2082.50", "1959.94"),
            ("60.13", "67.18", "63.01"),
        ),
        (
            _CERAMICA,
            "D2",
            "D1",
            ("1875.08", "1875.08", "1875.08"),
            ("60.13", "154.67", "98.80"),
        ),
        (_CHIMICA, "D2", "D1", ("2254.77", "2360.26", "2297.93"), None),
    ],
    ids=[f"{_CERAMICA}-category", f"{_CERAMICA}-position", f"{_CHIMICA}-position"],
)
def test_the_month_pays_the_ipo_of_the_higher_level(
    ccnl_id: str,
    lower: str,
    higher: str,
    base: tuple[str, str, str],
    ipo: tuple[str, str, str] | None,
) -> None:
    """The month of the lower level, of the higher one, and split by both."""
    split = (
        MonthSegment(date(2026, 3, 1), lower),
        MonthSegment(date(2026, 3, 10), higher),
        MonthSegment(date(2026, 3, 21), lower),
    )
    months = (_pay(ccnl_id, lower), _pay(ccnl_id, higher), _pay(ccnl_id, lower, split))

    assert tuple(m["BASE"] for m in months) == tuple(Decimal(v) for v in base)
    if ipo is not None:
        assert tuple(m["IPO"] for m in months) == tuple(Decimal(v) for v in ipo)


def test_an_element_equal_on_both_levels_is_not_split() -> None:
    """The Chimica elemento perequativo stays 31.00 in the split month."""
    split = (
        MonthSegment(date(2026, 3, 1), "D2"),
        MonthSegment(date(2026, 3, 10), "D1"),
        MonthSegment(date(2026, 3, 21), "D2"),
    )

    assert _pay(_CHIMICA, "D2", split)["ELEMENTO_PEREQUATIVO"] == Decimal("31.00")
