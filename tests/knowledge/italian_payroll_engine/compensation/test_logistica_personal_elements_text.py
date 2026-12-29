"""Logistica arts. 37 and 61: the elements of the TFR, and the personal ones.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 37 c. 2 (p. 54), the TFR base "composta tassativamente" of the minimo,
  the EPA, the scatti, the superminimi, the 13th and 14th, the terzo elemento,
  the indennità di funzione, the EDR of 2011 and the EDR of 2021;
- art. 61 c. 1 point 6 and note (p. 86): the terzo elemento of the workers
  with seniority up to 30 September 1981, 17.52 at the 3rd level;
- "Ex fondo di previdenza impiegati magazzini generali" (p. 123): an "assegno
  individuale 'ad personam' in cifra fissa" to the impiegati in force on 31
  May 1980, "parte integrante a tutti gli effetti della retribuzione di
  fatto".

Both are fixed amounts of a closed cohort: the caller states them as an
``IndividualElement``.

Level 3, June 2026, hired in 2005 with five scatti and a superminimo of
100.00: 1,916.84 + 30.00 + 121.35 + 100.00 + 9.75 + 9.70 = 2,187.64, over
13.5 is 162.05, less the 0.50% of the INPS base of 2,188 (10.94): 151.11.
Ten hours of overtime (hourly base without the EDR of 2021, 2,177.94 / 168 =
12.963929) are 168.53 of pay and no TFR: only the 0.50% moves, 0.84.

The terzo elemento: 17.52 on the month and on the tredicesima; 17.52 / 168 x
1.30 x 10 = 1.36 on ten hours of overtime (1.35 to 1.36 once the hour is
rounded); 17.52 / 13.5 = 1.30 less 0.09 of the 0.50%: 1.21 of TFR, a cent
for the rounding.  An assegno of 40.00: 40.00, 3.10 and 2.76.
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
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_LOGISTICA = "logistica-trasporto-confetra"

_CENT = Decimal("0.01")
_OVERTIME = OvertimeEvent(date(2026, 6, 9), Decimal(10))


def _run(
    hired: date,
    *elements: IndividualElement,
    events: tuple[OvertimeEvent, ...] = (),
    thirteenth: bool = False,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.thirteenth(2026, 12)
            if thirteenth
            else PayrollRun.regular(2026, 6),
            payment_date=date(2026, 12, 16) if thirteenth else date(2026, 6, 26),
            employment=Employment(
                ccnl_id=_LOGISTICA,
                roles=frozenset(),
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _tfr(result: PeriodResult) -> Decimal:
    (item,) = (i for i in result.pay_items if i.item_id.startswith("tfr_"))
    return item.amount


def test_the_tfr_counts_the_listed_elements() -> None:
    """Every element of the month: 2,187.64 / 13.5 less 10.94, 151.11."""
    superminimo = IndividualElement(code="superminimo", monthly=Decimal(100))
    result = _run(date(2005, 1, 1), superminimo)

    assert result.period_gross == Decimal("2187.64")
    assert _tfr(result) == Decimal("151.11")


def test_the_tfr_leaves_out_the_overtime() -> None:
    """'Tassativamente': 168.53 of overtime moves the 0.50% alone."""
    superminimo = IndividualElement(code="superminimo", monthly=Decimal(100))
    plain = _run(date(2005, 1, 1), superminimo)
    worked = _run(date(2005, 1, 1), superminimo, events=(_OVERTIME,))

    assert worked.period_gross - plain.period_gross == Decimal("168.53")
    assert abs(_tfr(worked) - _tfr(plain) + Decimal("0.84")) <= _CENT


def test_the_tredicesima_enters_the_tfr() -> None:
    """The 13th of a hire of 2024: 1,956.54 / 13.5 less 0.50% of 1,957, 135.14."""
    result = _run(date(2025, 6, 1), thirteenth=True)

    assert result.period_gross == Decimal("1956.54")
    assert _tfr(result) == Decimal("135.14")


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("code", "monthly", "hired", "overtime", "tfr"),
    [
        ("terzo_elemento", "17.52", date(1980, 6, 1), "1.36", "1.21"),
        ("assegno_ex_fondo", "40.00", date(1979, 6, 1), "3.10", "2.76"),
    ],
    ids=["terzo-elemento", "assegno-ex-fondo"],
)
def test_a_personal_element_enters_every_institute(
    code: str, monthly: str, hired: date, overtime: str, tfr: str
) -> None:
    """The month, the tredicesima, the hourly base and the TFR."""
    element, amount = IndividualElement(code=code, monthly=Decimal(monthly)), monthly
    plain, paid = _run(hired), _run(hired, element)
    hours = _run(hired, events=(_OVERTIME,)), _run(hired, element, events=(_OVERTIME,))
    extra = _run(hired, thirteenth=True), _run(hired, element, thirteenth=True)
    gained = hours[1].period_gross - hours[0].period_gross

    assert paid.period_gross - plain.period_gross == Decimal(amount)
    assert extra[1].period_gross - extra[0].period_gross == Decimal(amount)
    assert abs(gained - Decimal(amount) - Decimal(overtime)) <= _CENT
    assert abs(_tfr(paid) - _tfr(plain) - Decimal(tfr)) <= _CENT
