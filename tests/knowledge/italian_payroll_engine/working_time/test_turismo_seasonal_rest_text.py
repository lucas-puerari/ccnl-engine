"""The overtime a Turismo worker asks to rest is paid: art. 114 bis has expired.

Renewal of 18 January 2014, art. 114 bis c. 2 (p. 15): the parties agree "di
adottare in via sperimentale nell'arco della vigenza del presente contratto,
la seguente disciplina dell'orario medio".  Its c. 5 let the individual
contract move the term by the overtime rested, in place of the pay of art.
122.  The renewal of 5 July 2024 opens a new contract from 1 July 2024 (p.
57) and does not take the clause up again: it has expired since that day
(maintainer decision, 2026-12-23).

A level 4 on a seasonal fixed term from 1 June to 30 September 2026 works 10
overtime hours on 10 July:

- they are paid by art. 122 and art. 219 c. 1 (p. 181: "con la retribuzione
  ragguagliata ad ore maggiorata del trenta per cento"), on the hour of art.
  151 c. 1 (p. 135: "172 per il personale con orario normale di quaranta ore
  settimanali"): 1,695.69 / 172 = 9.858662...; x 1.30 x 10 = 128.1626, EUR
  128.16.  Small hotels, 1,688.98: 127.6555, EUR 127.66;
- stated as rested (``OvertimeEvent.banked``) they are refused, for a fixed
  term as for a permanent contract, and the message says to pay them.

A contract that ends on Saturday 3 October, three days past its term, is an
employment of four months and three days like any other.  The October run
pays the days, 1,695.69 x 3 / 26 = 195.656, EUR 195.66, and settles the 13th
on June-September and 3/26 of October, 1,695.69 x (4 + 3/26) / 12 = 581.535,
EUR 581.53, the 14th (from July) 1,695.69 x (3 + 3/26) / 12 = 440.227, EUR
440.23, the ferie of October, 26 x 3/26 / 12 = 0.25 days at 1/26 of the
month, EUR 16.30, and its permits, 104 x 3/26 / 12 = 1 hour at 1/172, EUR
9.86.  With no clause left that moves the term, the three days are owed the 20%
of D.Lgs. 81/2015 art. 22: 1,695.69 / 30 x 0.6 = 33.9138, EUR 33.91.  All of it
is in the TFR base: 195.66 + 581.53 + 440.23 + 16.30 + 9.86 + 33.91 = 1,277.49,
quota 1,277.49 / 13.5 = 94.629, EUR 94.63.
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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)
_MAIN = "turismo-federalberghi"
_SMALL = "turismo-federalberghi-alberghi-minori"
_SEASONAL = FixedTerm(
    renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=date(2026, 9, 30)
)


def _employment(
    ccnl: str, contract: FixedTerm | Permanent, period: EmploymentPeriod
) -> Employment:
    return Employment(
        ccnl_id=ccnl,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        contract_type=contract,
        employment_period=period,
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )


def _overtime_pay(
    ccnl: str, contract: FixedTerm | Permanent, *, banked: bool
) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=_employment(ccnl, contract, EmploymentPeriod(_HIRED)),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(OvertimeEvent(date(2026, 7, 10), Decimal(10), banked=banked),)
            ),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "overtime_earning"),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("ccnl", "expected"),
    [(_MAIN, "128.16"), (_SMALL, "127.66")],
    ids=[_MAIN, _SMALL],
)
def test_the_overtime_of_a_seasonal_worker_is_paid(ccnl: str, expected: str) -> None:
    """Arts. 122 and 219 c. 1: ten hours at 130% of the hour."""
    assert _overtime_pay(ccnl, _SEASONAL, banked=False) == Decimal(expected)


@pytest.mark.parametrize("contract", [_SEASONAL, Permanent()], ids=["term", "open"])
@pytest.mark.parametrize("ccnl", [_MAIN, _SMALL], ids=[_MAIN, _SMALL])
def test_the_hours_stated_as_rested_are_refused(
    ccnl: str, contract: FixedTerm | Permanent
) -> None:
    """No clause is left that defers them: the hours are to be paid."""
    with pytest.raises(MissingRuleError, match="the hours are to be paid"):
        _overtime_pay(ccnl, contract, banked=True)


@pytest.mark.census("turismo-federalberghi")
def test_the_days_past_the_term_are_ordinary_employment() -> None:
    """They accrue ratei, permits and TFR, and are owed the 20% of the law."""
    period = EmploymentPeriod(
        _HIRED, date(2026, 10, 3), TerminationCause.MUTUAL_AGREEMENT
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 10),
            payment_date=date(2026, 10, 27),
            employment=_employment(_MAIN, _SEASONAL, period),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )

    paid = {
        kind: [i.amount for i in result.pay_items if i.kind == kind]
        for kind in ("base_salary_earning", "extra_month_earning")
    }
    assert paid == {
        "base_salary_earning": [Decimal("195.66")],
        "extra_month_earning": [Decimal("581.53"), Decimal("440.23")],
    }
    (surcharge,) = (i for i in result.pay_items if "overrun" in i.item_id)
    assert surcharge.amount == Decimal("33.91")
    leave = {
        i.item_id: i.amount
        for i in result.pay_items
        if i.kind == "leave_settlement_item"
    }
    assert leave == {
        "leave_ferie_2026-10-regular": Decimal("16.30"),
        "leave_rol_2026-10-regular": Decimal("9.86"),
    }
    (tfr,) = (d for d in result.decisions if d.reason_code == "accrued")
    assert (tfr.inputs["base"], tfr.inputs["quota"]) == (
        Decimal("1277.49"),
        Decimal("94.63"),
    )
