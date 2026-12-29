"""Hand oracles: the injury of an apprentice measured on a qualified worker.

April 2026, injury on the 1st.  The apprentice is paid 2,400, 80 a day, and
contributes 6%; the qualified worker 3,000, 100 a day, 10%.  The waiting days
(2-4) are paid in full, so are the days from the first; half from the tenth day
(11 April), nothing from the twentieth (21 April).  INAIL: 60% of the pay / 200 x
40 / 6 x 13 / 12, 52 a day for the apprentice and 65 for the other.

- Waiting days: 300 x 0.90 / 0.94 = 287.23, against 240 of his own.
- 5-10 April: the qualified worker has 600, 390 from INAIL and 210 from the
  firm, 189 net: 579.  INAIL pays the apprentice 312: 267 / 0.94 = 284.04.
- 5-30 April: INAIL is above the half from the 11th, so the firm still pays the
  qualified worker 189 net, and INAIL 16 x 65 = 1,040 up to the 20th: 1,229.  INAIL
  pays the apprentice 832 on those days: 397 / 0.94 = 422.34.  From the 21st the
  firm owes nothing to either.
- INAIL counting ratei of 10 a day for the apprentice: 90 x 0.6 x 6 = 324, and
  (579 - 324) / 0.94 = 271.28.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.injury_models import InjuryIntegrationBand
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.models import InjuryRules
from italian_payroll_engine.absence.insured.qualified.rules import injury_month
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.services import InsuredTerms
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.term.rules import DailyQuota

_INJURY = date(2026, 4, 1)


def _pay(base: int, rate: str) -> MonthPay:
    return MonthPay(
        chain=MonthlyPayChain(base=Decimal(base), seniority=Decimal(0), allowances=()),
        quota=DailyQuota(DailyDivisorMethod.BY_30, Decimal(30)),
        extra_months=1,
        employee_rate=Decimal(rate),
    )


_OWN = _pay(2400, "0.06")
_QUALIFIED = _pay(3000, "0.10")


def _rules(*bands: tuple[int, str]) -> InjuryRules:
    work = load_ccnl("ced-assoced").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.injury is not None
    return InjuryRules(
        carenza_rate=Decimal(1),
        integration_bands=tuple(
            InjuryIntegrationBand(day_from=day, rate=Decimal(rate))
            for day, rate in bands
        ),
        provenance=work.insured_absence.injury.provenance,
    )


_ENDING = _rules((1, "1"), (10, "0.5"), (20, "0"))
_OPEN = _rules((1, "1"))


def _month(
    last: int,
    rules: InjuryRules | None,
    qualified: MonthPay | None,
    ratei: str | None = None,
) -> tuple[Decimal, ...]:
    terms = InsuredTerms(
        employed=(_INJURY, date(2026, 4, 30)),
        pay=_OWN,
        rates=load_insured_absence_rates(),
        rules=None,
        hourly_divisor=Decimal(200),
        weekly_hours=Decimal(40),
        permanent=False,
        rule="test",
        rule_version="1",
        qualified=qualified,
    )
    event = WorkInjuryEvent(
        _INJURY,
        date(2026, 4, 30),
        inail_extra_months_pay=None if ratei is None else Decimal(ratei),
    )
    span = _INJURY, date(2026, 4, last)
    pay = injury_month(event, span, terms, _OWN, rules, frozenset())
    return pay.deduction, pay.indemnity, pay.carenza, pay.integration


@pytest.mark.parametrize(
    ("last", "rules", "ratei", "expected"),
    [
        (10, _ENDING, None, ("720", "312", "287.23", "284.04")),
        (10, _OPEN, None, ("720", "312", "287.23", "284.04")),
        (30, _ENDING, None, ("2320", "1352", "287.23", "422.34")),
        (10, _ENDING, "10", ("720", "324", "287.23", "271.28")),
    ],
    ids=["whole-pay", "no-last-band", "past-the-last-band", "stated-ratei"],
)
def test_the_apprentice_reaches_the_net_of_the_qualified_worker(
    last: int, rules: InjuryRules, ratei: str | None, expected: tuple[str, ...]
) -> None:
    """The firm adds the net it lacks, grossed at the rate of the apprentice."""
    assert _month(last, rules, _QUALIFIED, ratei) == tuple(map(Decimal, expected))


@pytest.mark.parametrize(
    ("rules", "qualified", "expected"),
    [
        (_ENDING, None, ("720", "312", "240", "168")),
        (_ENDING, _pay(2400, "0.10"), ("720", "312", "240", "168")),
        (None, _QUALIFIED, ("720", "312", "144", "0")),
    ],
    ids=["not-compared", "already-above", "law-alone"],
)
def test_his_own_treatment_stays(
    rules: InjuryRules | None, qualified: MonthPay | None, expected: tuple[str, ...]
) -> None:
    """Without the clause, or above the net of the other, nothing changes."""
    assert _month(10, rules, qualified) == tuple(map(Decimal, expected))
