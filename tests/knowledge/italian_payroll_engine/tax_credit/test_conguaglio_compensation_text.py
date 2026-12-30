"""The somma esente and the ulteriore detrazione set against each other.

L. 207/2024 art. 1 c. 7 recovers what the conguaglio finds not due, in ten equal
installments above 60 EUR.  AdE circ. 4/E of 16 May 2025 (PDF sha256
fcee6be65b11257f3bd0984eac487e7b85216901234772e75623be98c3993cbe), par. 1.2:

- p. 17, a somma not due because the deduction is: "recupero di un ammontare pari
  all'importo erogato al netto dell'ulteriore detrazione fiscale spettante";
- p. 18, a deduction not due because the income is "diminuito fino a un valore pari
  o inferiore a 20.000 euro": the agent must "erogare la somma di cui al comma 4,
  effettuando la compensazione tra le somme a debito e quelle a credito", and only
  "l'importo erogato, al netto di quanto effettivamente spettante", above 60 EUR,
  is recovered in ten installments;
- p. 17, the 60 EUR are of the amount "anche complessivamente considerato";
- p. 18, at the end of the employment "in un'unica soluzione".

The workers are of level C3, metalmeccanici, in 2026; the thirteenth settles the year.
The somma is 4.8% of the taxable income above 15,000 EUR, 7.1% up to 8,500; the
deduction 1,000.00 between 20,000 and 32,000 EUR.  Before the conguaglio the months
gave 1,000 x days / 365.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.balance.obligation.models import (
    SOMMA_ESENTE_RECOVERY,
    ULTERIORE_RECOVERY,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    OvertimeEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    DependentRelationship,
    EmploymentPeriod,
    FamilyComposition,
    FixedTerm,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.integration.italian_payroll_engine.family.builders import declared_dependent
from tests.knowledge.italian_payroll_engine.irpef.oracles import net_irpef
from tests.unit.italian_payroll_engine.builders import EMPLOYER_50, year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.year.results import CompetenceYearResult

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_CCNL = "metalmeccanico-federmeccanica"
_ZERO = Decimal(0)
_LAST = "2026-12-thirteenth"
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)
_ADJUSTMENT = PayrollRun.adjustment(2026, 12)
_ALONE = CurrentYearTaxFacts.employment_only(2026, date(2026, 12, 1))


def _hours(weekly: int) -> dict[str, Any]:
    return {
        "weekly_hours": WeeklyHours(Decimal(weekly)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }


def _absence(hours: int, month: int = 12) -> AbsenceEvent:
    return AbsenceEvent(
        event_date=date(2026, month, 10),
        hours=Decimal(hours),
        hourly_rate=Decimal("12.50"),
    )


def _bonus(amount: int, month: int = 12) -> BonusEvent:
    return BonusEvent(date(2026, month, 10), Decimal(amount))


def _year(
    events: dict[str, tuple[WorkEvent, ...]],
    **employment: Any,  # noqa: ANN401
) -> CompetenceYearResult:
    return PayrollEngine.bundled().calculate_competence_year(
        year_plan(2026, _CCNL, "C3", events=events, **employment)
    )


def _posted(result: PeriodResult, credit: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if credit in i.item_id), _ZERO)


def _left(result: PeriodResult, kind: str) -> Decimal:
    plan = result.closing_state.cash.obligations.recovery_of(2026, kind)
    return _ZERO if plan is None else plan.residual


def _settled(result: PeriodResult) -> tuple[Decimal, Decimal]:
    """Return the IRPEF and the somma of the year, what is put off counted.

    Returns:
        The two amounts.
    """
    cash = result.closing_state.cash
    return (
        cash.tax.irpef + _left(result, ULTERIORE_RECOVERY),
        cash.somma_esente.net - _left(result, SOMMA_ESENTE_RECOVERY),
    )


def test_the_income_falls_to_twenty_thousand() -> None:
    """999.98 of deduction less a somma of 951.82: 48.16, all on the thirteenth.

    The somma is 19,829.55 x 4.8%.
    """
    last = _year({_LAST: (_absence(144),)}, **_hours(33)).period_results[-1]

    assert last.closing_state.cash.earnings.taxable == Decimal("19829.55")
    assert _posted(last, "somma_esente") == Decimal("951.82")
    assert last.closing_state.cash.obligations.recoveries == ()
    assert _settled(last) == (net_irpef(Decimal("19829.55")), Decimal("951.82"))


def test_the_income_rises_above_twenty_thousand() -> None:
    """A somma of 661.19 less 747.95 of deduction: nothing is put off.

    The months gave 252.05 of the 1,000.00 due.
    """
    last = _year({_LAST: (_bonus(1500),)}, **_hours(31)).period_results[-1]

    assert last.closing_state.cash.ulteriore_detrazione.net == Decimal(1000)
    assert _posted(last, "somma_esente") == Decimal("-661.19")
    assert last.closing_state.cash.obligations.recoveries == ()
    assert _settled(last) == (net_irpef(Decimal("21515.62")), _ZERO)


def test_the_income_rises_above_forty_thousand() -> None:
    """No somma to set against 999.98: 100.00 now and 899.98 in nine installments."""
    last = _year({_LAST: (_bonus(20000),)}).period_results[-1]

    assert _left(last, ULTERIORE_RECOVERY) == Decimal("899.98")
    assert _settled(last) == (net_irpef(Decimal("44113.10")), _ZERO)


def test_both_are_not_due() -> None:
    """A tenth of 437.81 and of 504.10 now, the rest in nine installments each."""
    events: dict[str, tuple[WorkEvent, ...]] = {
        "2026-07-regular": (_bonus(2500, 7),),
        _LAST: (_bonus(22000),),
    }
    last = _year(events, **_hours(31)).period_results[-1]

    assert _posted(last, "somma_esente") == Decimal("-43.78")
    assert _left(last, SOMMA_ESENTE_RECOVERY) == Decimal("394.03")
    assert _left(last, ULTERIORE_RECOVERY) == Decimal("453.69")
    assert _settled(last) == (net_irpef(Decimal("42332.92")), _ZERO)


def test_a_long_illness() -> None:
    """Three months of tax, a year with none: the 286.40 withheld come back.

    The somma is 6,950.81 x 7.1% = 493.51, 12.24 of it paid before: 481.27 now,
    above the 246.57 of deduction not due.
    """
    hired = date(2025, 1, 1)
    ill = SicknessEpisode(
        "long",
        date(2025, 7, 1),
        date(2026, 12, 31),
        hospital_stays=(),
        serious_illness=False,
        excluded_comporto_days=(),
    )
    last = _year(
        {f"2026-{month:02d}-regular": (ill,) for month in range(1, 13)},
        contract_type=FixedTerm(planned_months=24),
        employment_period=EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    ).period_results[-1]

    assert _posted(last, "irpef_refund") == Decimal("286.40")
    assert _posted(last, "somma_esente") == Decimal("481.27")
    assert _left(last, ULTERIORE_RECOVERY) == _ZERO
    assert _settled(last) == (_ZERO, Decimal("493.51"))


def test_the_end_of_the_employment() -> None:
    """All at once: the somma of 19,923.03 x 4.8% and the deduction."""
    last = _year(
        {"2026-11-regular": (_absence(130, 11),), _LAST: (_absence(100),)},
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 31)),
        **_hours(31),
    ).period_results[-1]

    assert last.closing_state.cash.obligations.recoveries == ()
    assert last.closing_state.cash.ulteriore_detrazione.net == _ZERO
    assert _settled(last) == (net_irpef(Decimal("19923.03")), Decimal("956.31"))


def _december(
    weekly: int,
    run: PayrollRun,
    current_year: CurrentYearTaxFacts,
    facts: PeriodFacts,
    after: PeriodResult | None = None,
) -> PeriodResult:
    """Return a run after the twelve months of ``weekly`` hours, or after ``after``.

    Returns:
        The result of the run.
    """
    opening = _year({}, **_hours(weekly)).period_results[-2] if after is None else after
    plan = year_plan(2026, _CCNL, "C3", **_hours(weekly))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, 12, 30),
            employment=plan.employment,
            employer=EMPLOYER_50,
            facts=facts,
            opening_state=opening.closing_state,
            current_year=current_year,
        )
    )


def _children(count: int) -> PeriodFacts:
    child = declared_dependent(DependentRelationship.CHILD, birth_date=date(2002, 1, 1))
    return PeriodFacts(family_composition=FamilyComposition((child,) * count))


def test_what_is_put_off_is_at_most_the_tax_of_the_year() -> None:
    """Five children and 20,000 EUR of rent, stated in December: a tax of 714.65.

    Without the children the year owes 4,194.05, none of it lowered by the 999.98
    given before.  Each child of 24 is worth 950 x 0.7325 = 695.88 (art. 12 TUIR).
    The nine installments put off are 714.64, not 899.98: the rest of what was not
    due is set against the refund.  The limit is our reading, the circular is silent.
    """
    last = _december(
        33, _THIRTEENTH, replace(_ALONE, other_income=Decimal(20000)), _children(5)
    )

    assert last.closing_state.cash.earnings.taxable == Decimal("21458.73")
    assert _left(last, ULTERIORE_RECOVERY) == Decimal("714.64")
    assert _settled(last)[0] == Decimal("4194.05") - 5 * Decimal("695.88")
    assert _posted(last, "irpef_refund") == Decimal("1020.93")


def test_an_adjustment_makes_the_somma_due_again() -> None:
    """864.28 not due with 22,000 EUR of rent, due once the rent is corrected.

    The plan of the thirteenth ends: the adjustment pays the 86.43 taken and what
    the 69.19 EUR of overtime add, in place of a second installment.
    """
    wrong = replace(_ALONE, other_income=Decimal(22000))
    thirteenth = _december(30, _THIRTEENTH, wrong, PeriodFacts())
    overtime = OvertimeEvent(
        event_date=date(2026, 12, 29), hours=Decimal(4), hourly_rate=Decimal(15)
    )
    corrected = _december(
        30, _ADJUSTMENT, _ALONE, PeriodFacts(events=(overtime,)), thirteenth
    )

    assert _left(thirteenth, SOMMA_ESENTE_RECOVERY) == Decimal("777.85")
    assert _posted(corrected, "somma_esente") == Decimal("161.84")
    assert corrected.closing_state.cash.obligations.recoveries == ()
    assert _settled(corrected) == (net_irpef(Decimal("19576.87")), Decimal("939.69"))
