"""The overtime a seasonal Pubblici Esercizi worker rests at the term.

CCNL Pubblici Esercizi of 8 February 2018, art. 127 (PDF p. 100): "(1) Le
prestazioni lavorative straordinarie eccedenti il normale orario di lavoro
settimanale potranno dare luogo, per i lavoratori stagionali, anziché al
trattamento economico di cui all'articolo 125, al godimento di riposi
compensativi di pari durata alla scadenza del contratto a termine che in tal
caso deve intendersi automaticamente prorogato. [...] (5) Il dipendente che
non intenda avvalersi di quanto previsto dal presente articolo è tenuto a
darne comunicazione scritta al datore di lavoro all'atto dell'assunzione."

A level 4 on a seasonal fixed term from 1 June to 30 September 2026 works 10
overtime hours on 10 July:

- rested (``OvertimeEvent.banked``): the month pays nothing for them, EUR 0;
- the worker who opted out is paid by art. 126 (p. 99: "maggiorata del 30
  per cento se diurno") on the hour of 1/172 (p. 116: "172 per il personale
  con orario normale di quaranta ore settimanali"): 1,828.11 / 172 x 1.30
  x 10 = 138.171, EUR 138.17;
- the heading of art. 127 is "Riposi compensativi lavoratori stagionali in
  aziende di stagione": banked hours are refused for a permanent worker, for
  a fixed term not seasonal (art. 89 c. 2, the activities of DPR 1525/1963)
  and in a business not seasonal (art. 89 c. 1, "uno o più periodi di
  chiusura al pubblico"); an ordinary business pays art. 126 without the
  supplement below: 1,692.69 / 172 x 1.30 x 10 = 127.937, EUR 127.94.

The pay of the seasonal worker has the supplement of art. 95 c. 1 (p. 87: "8
per cento per ingaggio oltre i due mesi"): 1,692.69 x 8% = 135.42, in all
1,828.11.

Three days of rest move the last day from 30 September to Saturday 3 October.
"(3) Conseguentemente il calcolo dei soli ratei di ferie e tredicesima e
quattordicesima mensilità terrà conto dell'intera diversa durata del rapporto e
la eventuale frazione di mese darà luogo alla liquidazione di tanti
ventiseiesimi di un dodicesimo delle gratifiche e delle ferie suddette per
quante sono le giornate risultanti": the October run pays 1,692.69 x 3 / 26 =
195.310, EUR 195.31, and 135.42 x 3 / 26 = 15.625, EUR 15.63, the 13th on
June-September and 3/26 of October, 1,828.11 x (4 + 3/26) / 12 = 626.948, EUR
626.95, the 14th (from July) 1,828.11 x (3 + 3/26) / 12 = 474.605, EUR 474.61,
and the ferie of 3/26 of a twelfth, 1,828.11 x 3 / 26 / 12 = 17.578, EUR 17.58.
Without the clause FIPE cumulates the fractions of a month (arts. 135 c. 9,
183-184): 3 days alone accrue nothing, the 13th would be 1,828.11 x 4 / 12 =
609.37. "(4) E' comunque escluso da tale criterio di computo il trattamento di
fine rapporto": read for the worker, the TFR keeps its own rule and accrues on
the pay of the extension: (210.94 + 626.95 + 474.61 + 17.58) / 13.5 = 1,330.08
/ 13.5 = 98.524, EUR 98.52.

Read for the worker, the clause never pays less than the cumulated count the
CCNL sets for the other workers: each item takes the higher of the two. A
worker hired on Monday 15 June has 16 days in June (14 working days, Monday to
Saturday) and 3 in October: for the 13th the 26ths give (14 + 3) / 26 = 0.654
of a rateo, the cumulated days 16 + 3 = 19 one rateo (art. 183 c. 2: "per la
eventuale frazione residua pari o superiore a quindici giorni"), so 1,828.11 x
(3 + 1) / 12 = 609.37, not 1,828.11 x (3 + 17/26) / 12 = 556.64. The 14th (from
July) has only the 3 October days: 3/26 against nothing, 474.61. The ferie of
October take the 3/26, 17.58. The TFR base is 210.94 + 609.37 + 474.61 + 17.58
= 1,312.50, / 13.5 = 97.222, EUR 97.22.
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
    PeriodResult,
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

_CCNL = "pubblici-esercizi-fipe-angem"
_HIRED = date(2026, 6, 1)


def _seasonal(term: date) -> FixedTerm:
    return FixedTerm(
        renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=term
    )


def _employment(
    contract: FixedTerm | Permanent, period: EmploymentPeriod
) -> Employment:
    return Employment(
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        contract_type=contract,
        employment_period=period,
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )


def _employer(business: str) -> EmployerProfile:
    return EmployerProfile(
        headcount=Headcount(20), options={"seasonal_business": business}
    )


def _overtime_pay(
    contract: FixedTerm | Permanent, *, banked: bool, business: str = "seasonal"
) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=_employment(contract, EmploymentPeriod(_HIRED)),
            employer=_employer(business),
            facts=PeriodFacts(
                events=(OvertimeEvent(date(2026, 7, 10), Decimal(10), banked=banked),)
            ),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if i.kind == "overtime_earning"),
        Decimal(0),
    )


def _october(
    term: date, hired: date = _HIRED, business: str = "seasonal"
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 10),
            payment_date=date(2026, 10, 27),
            employment=_employment(
                _seasonal(term),
                EmploymentPeriod(
                    hired, date(2026, 10, 3), TerminationCause.MUTUAL_AGREEMENT
                ),
            ),
            employer=_employer(business),
            facts=PeriodFacts(),
        )
    )


def _paid(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("banked", "expected"),
    [(True, "0"), (False, "138.17")],
    ids=["rested", "opted-out"],
)
def test_the_rested_overtime_of_a_seasonal_worker_is_not_paid(
    *, banked: bool, expected: str
) -> None:
    """Art. 127 c. 1: the rest of equal length replaces the treatment of art. 125."""
    contract = _seasonal(date(2026, 9, 30))
    assert _overtime_pay(contract, banked=banked) == Decimal(expected)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_permanent_worker_has_no_seasonal_rest() -> None:
    """Art. 127 is for the seasonal workers only."""
    with pytest.raises(MissingRuleError, match="the hours are to be paid"):
        _overtime_pay(Permanent(), banked=True)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("exclusion", "business"),
    [
        (NaspiExclusion.SEASONAL, "ordinary"),
        (NaspiExclusion.REPLACEMENT, "seasonal"),
        (None, "seasonal"),
    ],
    ids=["ordinary-business", "replacement", "reason-not-stated"],
)
def test_the_rest_is_for_a_seasonal_worker_of_a_seasonal_business(
    exclusion: NaspiExclusion | None, business: str
) -> None:
    """Art. 127, heading: "lavoratori stagionali in aziende di stagione"."""
    contract = FixedTerm(
        renewals=0, naspi_exclusion=exclusion, term_ends_on=date(2026, 9, 30)
    )
    with pytest.raises(MissingRuleError, match="the hours are to be paid"):
        _overtime_pay(contract, banked=True, business=business)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_overtime_in_an_ordinary_business_is_paid() -> None:
    """Art. 126: 1,692.69 / 172 x 1.30 x 10 = 127.94, no supplement of art. 95."""
    contract = _seasonal(date(2026, 9, 30))
    paid = _overtime_pay(contract, banked=False, business="ordinary")
    assert paid == Decimal("127.94")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_late_end_in_an_ordinary_business_cumulates_the_fractions() -> None:
    """Arts. 183-184: 1,692.69 x 4 / 12 and x 3 / 12, the 3 days alone nothing."""
    result = _october(date(2026, 9, 30), business="ordinary")

    assert _paid(result, "extra_month_earning") == [
        Decimal("564.23"),
        Decimal("423.17"),
    ]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_rest_extends_the_contract_and_its_ratei_by_26ths() -> None:
    """Art. 127 c. 3: the days of rest past the term accrue in 26ths."""
    result = _october(date(2026, 9, 30))

    assert _paid(result, "base_salary_earning") == [Decimal("195.31")]
    assert _paid(result, "extra_month_earning") == [
        Decimal("626.95"),
        Decimal("474.61"),
    ]
    assert Decimal("17.58") in _paid(result, "leave_settlement_item")
    (tfr,) = (d for d in result.decisions if d.reason_code == "accrued")
    assert (tfr.inputs["base"], tfr.inputs["quota"]) == (
        Decimal("1330.08"),
        Decimal("98.52"),
    )


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_contract_ended_at_its_term_cumulates_the_fractions() -> None:
    """Arts. 135 and 183-184: without the extension 3 days alone accrue nothing."""
    result = _october(date(2026, 10, 3))

    assert _paid(result, "extra_month_earning") == [
        Decimal("609.37"),
        Decimal("457.03"),
    ]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_extension_never_pays_less_than_the_cumulated_days() -> None:
    """Art. 127 c. 3 read for the worker: the higher of 26ths and cumulated days."""
    result = _october(date(2026, 9, 30), hired=date(2026, 6, 15))

    assert _paid(result, "extra_month_earning") == [
        Decimal("609.37"),
        Decimal("474.61"),
    ]
    assert Decimal("17.58") in _paid(result, "leave_settlement_item")
    (tfr,) = (d for d in result.decisions if d.reason_code == "accrued")
    assert (tfr.inputs["base"], tfr.inputs["quota"]) == (
        Decimal("1312.50"),
        Decimal("97.22"),
    )
