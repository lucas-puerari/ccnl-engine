"""Pay under a substitute tax and the credits measured on the year's income.

The sources, each read whole on 23 December 2026:

- D.L. 3/2020 art. 1 c. 1 (Normattiva, in force on 23 December 2026): the
  trattamento integrativo is due "qualora l'imposta lorda determinata sui
  redditi di cui agli articoli 49 [...] sia di importo superiore a quello della
  detrazione spettante ai sensi dell'articolo 13, comma 1 [...] diminuita
  dell'importo di 75 euro", up to 15,000 EUR of reddito complessivo.
- TUIR art. 3 c. 3 lett. a): the income under "imposta sostitutiva" is outside
  the base, so outside the reddito complessivo.
- AdE circ. 2/E of 24 February 2026 (PDF sha256
  5847d45c1c1c7f21b4574bf2487289ac4268fb14b661f5165efe2a73030109d1), p. 7, for
  the renewals: it "va computato nel reddito complessivo da lavoro dipendente,
  per verificare se l'imposta lorda determinata in relazione a quest'ultimo è
  superiore alla relativa detrazione da lavoro dipendente"; p. 12 repeats it
  for the night, holiday and shift supplements.
- AdE circ. 28/E of 15 June 2016 (PDF sha256
  37035316df062252dee5b82b6d254cdabbd9da96808d575b428b98390a679b0a), par. 1.5,
  pp. 18-19, for the premi di risultato: they stay out of the income of the
  deductions and of the thresholds, and count "nei casi in cui il diritto a
  percepire il bonus venisse meno [...] per assenza di imposta da versare".
- AdE, circolare di liquidazione mod. 730/2026 (PDF sha256
  7bd481daa0cb0fbbd4e35358c64cf9453625ebe441b52060f576ec3a8106f7a1), par.
  8.2.3-8.2.6, pp. 128-134: the same test, computed on the ordinary income plus
  "Totale_Importi_Imposta_Sostitutiva" with the deduction of that sum; above
  15,000 EUR the credit is the deductions less the ordinary gross tax.

The gross tax is 23% (art. 11 TUIR) and the deduction 1,955.00, so the test
passes above 1,880.00.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache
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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import BonusEvent, NightShiftEvent
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    EmployerActivity,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    SubstituteTaxRegime,
    WeeklyHours,
    WorkerCategory,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.decision.models import CalculationDecision

_D = Decimal
_HIRED = date(2025, 1, 1)
_TURISMO = "turismo-federalberghi"
_COMMERCIO = "commercio-confcommercio"
_METAL = "metalmeccanico-federmeccanica"
_CREDIT = "trattamento_integrativo"


@cache
def _engine() -> PayrollEngine:
    return PayrollEngine.bundled()


def _run(
    ccnl_id: str,
    level: str,
    hours: int,
    month: int,
    *,
    events: tuple[BonusEvent | NightShiftEvent, ...] = (),
    opening: PeriodState | None = None,
    waived: bool = False,
    other_income: Decimal | None = None,
    kind: Callable[[int, int], PayrollRun] = PayrollRun.regular,
) -> PeriodResult:
    regimes = frozenset({SubstituteTaxRegime.RINNOVO}) if waived else frozenset()
    return _engine().calculate_period(
        PeriodInput(
            run=kind(2026, month),
            payment_date=date(2026, month, 28),
            opening_state=opening or PeriodState.zero(),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                sector=EmploymentSector.PRIVATE,
                weekly_hours=WeeklyHours(_D(hours)),
                full_time_weekly_hours=WeeklyHours(_D(40)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), activity=EmployerActivity.OTHER
            ),
            prior_year=PriorYearTaxFacts(
                employment_income=_D(12000), waived_regimes=regimes
            ),
            current_year=None
            if other_income is None
            else replace(
                CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1)),
                other_income=other_income,
            ),
            facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="A005",
                family_composition=FamilyComposition(),
                events=events,
            ),
        )
    )


def _credit(result: PeriodResult) -> CalculationDecision:
    return next(d for d in result.decisions if d.capability == _CREDIT)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "hours", "ordinary", "increments", "tested", "net"),
    [
        # 7,888.66 + 624.96 = 8,513.62 x 23% = 1,958.13; 1,814.39 alone.
        (_TURISMO, "6s", 18, "7888.66", "624.96", "1958.13", "731.01"),
        # 7,776.59 + 616.00 = 8,392.59 x 23% = 1,930.30; 1,788.62 alone.
        (_TURISMO, "4", 16, "7776.59", "616.00", "1930.30", "722.45"),
        # 7,696.14 + 682.92 = 8,379.06 x 23% = 1,927.18; 1,770.11 alone.
        (_COMMERCIO, "5", 16, "7696.14", "682.92", "1927.18", "720.82"),
    ],
)
def test_the_increment_taxed_at_5_counts_in_the_test_of_the_credit(
    ccnl_id: str,
    level: str,
    hours: int,
    ordinary: str,
    increments: str,
    tested: str,
    net: str,
) -> None:
    """The credit of March is due with the 5% as it is with the ordinary tax."""
    result = _run(ccnl_id, level, hours, 3)

    decision = _credit(result)
    assert decision.reason_code == "full_amount"
    assert decision.inputs["tested_irpef_gross"] == _D(tested)
    assert decision.inputs["tested_work_deduction"] == _D("1955.00")
    assert _D(str(decision.inputs["irpef_gross"])) < _D("1880.00")
    assert decision.inputs["taxable_income"] == _D(ordinary)
    assert decision.inputs["substitute_income"] == _D(increments)
    assert result.period_net == _D(net)
    waived = _credit(_run(ccnl_id, level, hours, 3, waived=True))
    assert waived.amount == decision.amount == _D("1200.00")
    assert waived.inputs["substitute_income"] == _D(0)


def test_below_the_threshold_with_the_increment_the_credit_is_not_due() -> None:
    """Commercio, level 4, 14 hours: 1,812.04 with the increment, not 1,880."""
    decision = _credit(_run(_COMMERCIO, "4", 14, 3))

    assert decision.reason_code == "irpef_not_above_work_deduction"
    assert decision.inputs["tested_irpef_gross"] == _D("1812.04")


@pytest.mark.parametrize(
    ("event", "income", "tested"),
    [
        # 200.00 less 18.98 of INPS: 8,127.31 + 181.02 = 8,308.33 x 23%.
        (
            BonusEvent(
                event_date=date(2026, 1, 15), amount=_D(200), kind="productivity_bonus"
            ),
            "181.02",
            "1910.92",
        ),
        # Taxed on its gross: 8,117.82 + 100.00 = 8,217.82 x 23%.
        (
            NightShiftEvent(event_date=date(2026, 1, 15), supplement_amount=_D(100)),
            "100.00",
            "1890.10",
        ),
        # An increment paid as an event, on its gross like the supplement.
        (
            BonusEvent(
                event_date=date(2026, 1, 15),
                amount=_D(100),
                kind="contract_renewal",
                agreement_signed_on=date(2025, 11, 22),
            ),
            "100.00",
            "1890.10",
        ),
    ],
    ids=["premio-di-risultato", "night-15-percent", "renewal-event-5-percent"],
)
def test_every_substitute_tax_counts_and_the_state_keeps_it(
    event: BonusEvent | NightShiftEvent, income: str, tested: str
) -> None:
    """Federmeccanica C1, 14 hours: 1,869.28 alone; due on the next month too."""
    alone = _credit(_run(_METAL, "C1", 14, 1))
    assert alone.reason_code == "irpef_not_above_work_deduction"
    assert alone.inputs["tested_irpef_gross"] == _D("1869.28")

    paid = _run(_METAL, "C1", 14, 1, events=(event,))
    decision = _credit(paid)
    assert decision.reason_code == "full_amount"
    assert decision.inputs["substitute_income"] == _D(income)
    assert decision.inputs["tested_irpef_gross"] == _D(tested)

    following = _credit(_run(_METAL, "C1", 14, 2, opening=paid.closing_state))
    assert following.reason_code == "full_amount"
    assert following.inputs["substitute_income"] == _D(income)


def test_other_income_does_not_enter_the_test() -> None:
    """Turismo, level 4, 18 hours: 8,748.60 of pay and 6,200 of other income.

    The reddito complessivo is 14,948.60, under 15,000; with the 693.00 taxed
    at 5% the sum would be 15,641.60, where the deduction is above 3,000.  The
    deduction of the test is taken "in base ai soli redditi che danno
    potenzialmente diritto al credito" (circolare 730/2026 par. 8.2.3.3).
    """
    decision = _credit(_run(_TURISMO, "4", 18, 3, other_income=_D(6200)))

    assert decision.reason_code == "full_amount"
    assert decision.inputs["taxable_income"] == _D("14948.60")
    assert decision.inputs["substitute_income"] == _D("693.00")
    assert decision.inputs["tested_work_deduction"] == _D("1955.00")


def test_full_time_pay_does_not_move() -> None:
    """Above 15,000 EUR the credit compares the ordinary tax: rigo 16 of the 730."""
    result = _run(_TURISMO, "4", 40, 3)

    decision = _credit(result)
    assert decision.reason_code == "deductions_not_above_irpef"
    assert decision.inputs["taxable_income"] == _D("19441.24")
    assert decision.inputs["irpef_gross"] == _D("4471.49")
    assert result.period_net == _D("1469.15")


def test_the_fourteenth_measures_the_income_of_the_other_months() -> None:
    """The somma esente of the quattordicesima is due in June, not in December.

    The income of the year without the increments is 19,407, below 20,000 EUR
    (L. 207/2024 art. 1 c. 4).  The increments of the months still to come
    lifted the projection of this run alone to 20,422.
    """
    june = _run(_TURISMO, "4", 40, 6)
    fourteenth = _run(
        _TURISMO,
        "4",
        40,
        6,
        kind=PayrollRun.fourteenth,
        opening=june.closing_state,
    )

    of_june = _credit(june).inputs["taxable_income"]
    of_run = _credit(fourteenth).inputs["taxable_income"]
    assert abs(_D(str(of_june)) - _D(str(of_run))) < _D("0.10")
    assert fourteenth.closing_state.cash.somma_esente.recognized > (
        june.closing_state.cash.somma_esente.recognized
    )
