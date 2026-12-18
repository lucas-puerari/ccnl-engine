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
  con orario normale di quaranta ore settimanali"): 1,692.69 / 172 x 1.30
  x 10 = 127.937, EUR 127.94;
- a worker not on a fixed term has no rest of art. 127: banked hours are
  refused.

Three days of rest move the last day from 30 September to Saturday 3 October.
"(3) Conseguentemente il calcolo dei soli ratei di ferie e tredicesima e
quattordicesima mensilità terrà conto dell'intera diversa durata del rapporto
e la eventuale frazione di mese darà luogo alla liquidazione di tanti
ventiseiesimi di un dodicesimo delle gratifiche e delle ferie suddette per
quante sono le giornate risultanti": the October run pays 1,692.69 x 3 / 26 =
195.310, EUR 195.31, the 13th on June-September and 3/26 of October,
1,692.69 x (4 + 3/26) / 12 = 580.506, EUR 580.51, the 14th (from July)
1,692.69 x (3 + 3/26) / 12 = 439.449, EUR 439.45, and the ferie of 3/26 of a
twelfth, 1,692.69 x 3 / 26 / 12 = 16.276, EUR 16.28.  Without the clause
FIPE cumulates the fractions of a month (arts. 135 c. 9, 183-184): 3 days
alone accrue nothing, the 13th would be 1,692.69 x 4 / 12 = 564.23.  "(4) E'
comunque escluso da tale criterio di computo il trattamento di fine rapporto":
read for the worker, the TFR keeps its own rule and accrues on the pay of the
extension: (195.31 + 580.51 + 439.45 + 16.28) / 13.5 = 1,231.55 / 13.5 =
91.226, EUR 91.23.

Read for the worker, the clause never pays less than the cumulated count the
CCNL sets for the other workers: each item takes the higher of the two.  A
worker hired on Monday 15 June has 16 days in June (14 working days, Monday
to Saturday) and 3 in October: for the 13th the 26ths give (14 + 3) / 26 =
0.654 of a rateo, the cumulated days 16 + 3 = 19 one rateo (art. 183 c. 2:
"per la eventuale frazione residua pari o superiore a quindici giorni"), so
1,692.69 x (3 + 1) / 12 = 564.23, not 1,692.69 x (3 + 17/26) / 12 =
515.40.  The 14th (from July) has only the 3 October days: 3/26 against
nothing, 439.45.  The ferie of October take the 3/26, 16.28.  The TFR base is
195.31 + 564.23 + 439.45 + 16.28 = 1,215.27, / 13.5 = 90.020, EUR 90.02.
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
    PeriodResult,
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


def _overtime_pay(contract: FixedTerm | Permanent, *, banked: bool) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=_employment(contract, EmploymentPeriod(_HIRED)),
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


def _october(term: date, hired: date = _HIRED) -> PeriodResult:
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
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )


def _paid(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("banked", "expected"),
    [(True, "0"), (False, "127.94")],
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
    with pytest.raises(MissingRuleError, match="bank rule"):
        _overtime_pay(Permanent(), banked=True)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_rest_extends_the_contract_and_its_ratei_by_26ths() -> None:
    """Art. 127 c. 3: the days of rest past the term accrue in 26ths."""
    result = _october(date(2026, 9, 30))

    assert _paid(result, "base_salary_earning") == [Decimal("195.31")]
    assert _paid(result, "extra_month_earning") == [
        Decimal("580.51"),
        Decimal("439.45"),
    ]
    assert Decimal("16.28") in _paid(result, "leave_settlement_item")
    (tfr,) = (d for d in result.decisions if d.reason_code == "accrued")
    assert (tfr.inputs["base"], tfr.inputs["quota"]) == (
        Decimal("1231.55"),
        Decimal("91.23"),
    )


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_contract_ended_at_its_term_cumulates_the_fractions() -> None:
    """Arts. 135 and 183-184: without the extension 3 days alone accrue nothing."""
    result = _october(date(2026, 10, 3))

    assert _paid(result, "extra_month_earning") == [
        Decimal("564.23"),
        Decimal("423.17"),
    ]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_extension_never_pays_less_than_the_cumulated_days() -> None:
    """Art. 127 c. 3 read for the worker: the higher of 26ths and cumulated days."""
    result = _october(date(2026, 9, 30), hired=date(2026, 6, 15))

    assert _paid(result, "extra_month_earning") == [
        Decimal("564.23"),
        Decimal("439.45"),
    ]
    assert Decimal("16.28") in _paid(result, "leave_settlement_item")
    (tfr,) = (d for d in result.decisions if d.reason_code == "accrued")
    assert (tfr.inputs["base"], tfr.inputs["quota"]) == (
        Decimal("1215.27"),
        Decimal("90.02"),
    )
