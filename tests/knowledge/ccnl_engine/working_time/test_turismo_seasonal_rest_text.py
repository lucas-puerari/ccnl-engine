"""The overtime a seasonal Turismo worker rests at the end of the contract.

Renewal of 18 January 2014, art. 114 bis c. 5 (pp. 15-16; art. 123 of the
2010 text is abrogated by c. 12, p. 17): "Il contratto individuale potrà
consentire che la data esatta di scadenza sia determinata tenendo conto di
eventuali riposi compensativi [...]. In tal caso, in luogo del trattamento di
cui all'articolo 122 e al comma 4 del presente articolo, si terrà conto della
maggiore durata del rapporto ai soli fini del calcolo dei ratei di ferie,
tredicesima e quattordicesima mensilità, con esclusione del trattamento di
fine rapporto e di ogni altro istituto di legge e contrattuale."

The clause is opt-in by the individual contract.  A level 4 on a seasonal
fixed term from 1 June to 30 September 2026 works 10 overtime hours on 10
July:

- rested under the clause (``OvertimeEvent.banked``): the month pays nothing
  for them, EUR 0;
- without the clause they are paid by art. 122 and art. 219 c. 1 (p. 181:
  "maggiorata del trenta per cento"), on the hour of art. 151 c. 1 (p. 135:
  "172 per il personale con orario normale di quaranta ore settimanali"):
  1,695.69 / 172 = 9.858662...; x 1.30 x 10 = 128.1626, EUR 128.16;
- a worker not on a fixed term has no such rest: banked hours are refused.

Three days of rest move the last day from 30 September to Saturday 3
October.  The October run pays the days, 1,695.69 x 3 / 26 = 195.656, EUR
195.66, and settles the 13th on June-September and 3/26 of October,
1,695.69 x (4 + 3/26) / 12 = 581.531, EUR 581.53, the 14th (from July)
1,695.69 x (3 + 3/26) / 12 = 440.227, EUR 440.23, and the ferie of October,
26 days x 3/26 / 12 = 0.25 days at 1/26 of the month, EUR 16.30.  "Ogni
altro istituto" is left out: the permits of art. 111 do not accrue on the
extension, so no hour of them is settled.  The TFR base leaves out the
extension: the 195.66 of its days, 3/26 of 4 + 3/26 months of the 13th
(581.53 x 0.115385 / 4.115385 = 16.30), the same of the 14th (440.23 x
0.115385 / 3.115385 = 16.30) and the 0.25 days of ferie (16.30):
195.66 + 581.53 + 440.23 + 16.30 - 244.56 = 989.16, quota 989.16 / 13.5 =
73.271, EUR 73.27.  The INPS base keeps every euro paid.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.errors import MissingRuleError
from ccnl_engine.events import OvertimeEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)
_SEASONAL = FixedTerm(
    renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=date(2026, 9, 30)
)


def _overtime_pay(contract: FixedTerm | Permanent, *, banked: bool) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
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


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("banked", "expected"),
    [(True, "0"), (False, "128.16")],
    ids=["rested", "not-agreed"],
)
def test_the_rested_overtime_of_a_seasonal_worker_is_not_paid(
    *, banked: bool, expected: str
) -> None:
    """C. 5: the rest at the term replaces the treatment of art. 122."""
    assert _overtime_pay(_SEASONAL, banked=banked) == Decimal(expected)


@pytest.mark.census("turismo-federalberghi")
def test_a_permanent_worker_has_no_seasonal_rest() -> None:
    """C. 5 is for the seasonal and fixed-term workers only."""
    with pytest.raises(MissingRuleError, match="bank rule"):
        _overtime_pay(Permanent(), banked=True)


@pytest.mark.census("turismo-federalberghi")
def test_the_rest_extends_the_contract_and_its_ratei_by_26ths() -> None:
    """C. 5: the extension counts for the ratei alone, not the permits nor the TFR."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 10),
            payment_date=date(2026, 10, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=_SEASONAL,
                employment_period=EmploymentPeriod(
                    _HIRED, date(2026, 10, 3), TerminationCause.MUTUAL_AGREEMENT
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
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
    leave = {
        i.item_id: i.amount
        for i in result.pay_items
        if i.kind == "leave_settlement_item"
    }
    assert leave == {"leave_ferie_2026-10-regular": Decimal("16.30")}
    (tfr,) = (d for d in result.decisions if d.reason_code == "accrued")
    assert (tfr.inputs["base"], tfr.inputs["quota"]) == (
        Decimal("989.16"),
        Decimal("73.27"),
    )
    (inps,) = result.contribution_breakdown.components[:1]
    assert inps.base == Decimal(1234)
