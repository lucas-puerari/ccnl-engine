"""The overtime a seasonal Turismo worker rests at the end of the contract.

CCNL Turismo of 20 February 2010, art. 123 (p. 120): "(1) Le prestazioni
lavorative straordinarie eccedenti il normale orario di lavoro settimanale
potranno dare luogo, per i lavoratori stagionali, anziché al trattamento
economico di cui all'articolo 122, al godimento di riposi compensativi di pari
durata alla scadenza del contratto a termine che in tal caso deve intendersi
automaticamente prorogato. [...] (5) Il dipendente che non intenda avvalersi
di quanto previsto dal presente articolo è tenuto a darne comunicazione
scritta al datore di lavoro all'atto dell'assunzione."

A level 4 on a seasonal fixed term from 1 June to 30 September 2026 works 10
overtime hours on 10 July:

- rested (``OvertimeEvent.banked``): the month pays nothing for them, EUR 0;
- the worker who opted out is paid by art. 122 and art. 219 c. 1 (p. 181:
  "maggiorata del trenta per cento"), on the hour of art. 151 c. 1 (p. 135:
  "172 per il personale con orario normale di quaranta ore settimanali"):
  1,695.69 / 172 = 9.858662...; x 1.30 x 10 = 128.1626, EUR 128.16;
- a worker not on a fixed term has no rest of art. 123: banked hours are
  refused.

The rest extends the term (c. 1, "automaticamente prorogato"): three days of
rest move the last day from 30 September to Saturday 3 October.  "(3) [...] la
eventuale frazione di mese darà luogo alla liquidazione di tanti ventiseiesimi
di un dodicesimo delle gratifiche e delle ferie suddette per quante sono le
giornate risultanti": the October run pays 1,695.69 x 3 / 26 = 195.656, EUR
195.66, and settles the 13th on June-September and 3/26 of October,
1,695.69 x (4 + 3/26) / 12 = 581.531, EUR 581.53, and the 14th (from July)
1,695.69 x (3 + 3/26) / 12 = 440.227, EUR 440.23.  The ferie of October
accrue in 26ths too (art. 225 c. 1), 3/26 of a twelfth, paid at the daily
pay of 1/26 (1,695.69 x 3/26 / 12 = 16.304, EUR 16.30).  "(4) E' comunque
escluso da tale criterio di computo il trattamento di fine rapporto": read
for the worker, the TFR keeps its own rule and accrues on the pay of the
extension: (195.66 + 581.53 + 440.23 + 16.30 + 9.86 of permits) / 13.5 =
1,243.58 / 13.5 = 92.117, EUR 92.12.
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
    ids=["rested", "opted-out"],
)
def test_the_rested_overtime_of_a_seasonal_worker_is_not_paid(
    *, banked: bool, expected: str
) -> None:
    """Art. 123 c. 1: the rest of equal length replaces the treatment of art. 122."""
    assert _overtime_pay(_SEASONAL, banked=banked) == Decimal(expected)


@pytest.mark.census("turismo-federalberghi")
def test_a_permanent_worker_has_no_seasonal_rest() -> None:
    """Art. 123 is for the seasonal workers only."""
    with pytest.raises(MissingRuleError, match="bank rule"):
        _overtime_pay(Permanent(), banked=True)


@pytest.mark.census("turismo-federalberghi")
def test_the_rest_extends_the_contract_and_its_ratei_by_26ths() -> None:
    """Art. 123 c. 3: the days of rest past the term accrue in 26ths."""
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
    leave = [i.amount for i in result.pay_items if i.kind == "leave_settlement_item"]
    assert Decimal("16.30") in leave
    (tfr,) = (d for d in result.decisions if d.reason_code == "accrued")
    assert (tfr.inputs["base"], tfr.inputs["quota"]) == (
        Decimal("1243.58"),
        Decimal("92.12"),
    )
