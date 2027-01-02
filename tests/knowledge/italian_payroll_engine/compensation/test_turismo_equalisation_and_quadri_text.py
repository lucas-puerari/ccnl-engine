"""Federalberghi signed texts, PDFs a84052fc9e30 and 47f71f5f3f9e.

Renewal art. 13, pp. 11-12: "Per i lavoratori a tempo parziale,
l'ammontare del premio sarà calcolato in proporzione all'entità della
prestazione lavorativa"; the November 2027 table lists A/B 186 EUR,
levels 1-3 158, 4-5 140, 6s-7 112. Where absent, "l'azienda destinerà
la somma di euro 140 a strumenti di welfare" (scan, OCR corrected).
Art. 145, p. 133: "Ai Quadri è riconosciuta una indennità di funzione
mensile, assorbibile fino a concorrenza dai trattamenti economici
individuali"; January 2009: A 75 EUR, B 70 EUR (scan, OCR corrected).
Art. 158, p. 140: "sei scatti triennali" (scan, OCR corrected):
3 years x 12 = 36 months; level A's table gives 40.80 EUR per step.
Art. 151, p. 135: "172 per il personale con orario normale di quaranta
ore settimanali" (scan, OCR corrected); 44 and 45 hours use 190 and 192.

A quadro B with an individual element of 50: paid in the twelve ordinary months
only, it leaves the 13th its whole 70; paid in the extra months too, the 13th
pays 20.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.equalisation.models import EqualisationElement
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_C = load_ccnl("turismo-federalberghi")


def _equalisation() -> EqualisationElement:
    result = _C.parameters.equalisation_element
    if result is None:
        pytest.fail("missing equalisation")
    return result


@pytest.mark.census("turismo-federalberghi")
def test_forty_hour_week_uses_172_hourly_divisor() -> None:
    """The 40-hour week uses 172 hours monthly; 44 and 45 use 190 and 192."""
    work = _C.work_rules
    if work is None or work.time_supplements is None:
        pytest.fail("missing working time")
    assert _C.parameters.hourly_divisor.value_at(date(2026, 6, 1)) == Decimal(172)
    assert [
        (d.weekly_hours, d.divisor) for d in work.time_supplements.week_divisors
    ] == [(Decimal(44), Decimal(190)), (Decimal(45), Decimal(192))]


@pytest.mark.census("turismo-federalberghi")
def test_equalisation_is_prorated_for_part_time() -> None:
    """Part-time workers receive the equalisation amount in proportion to hours."""
    assert _equalisation().part_time_proportional


@pytest.mark.census("turismo-federalberghi")
def test_november_2027_equalisation_follows_level_table() -> None:
    """November 2027 equalisation is 186, 158, 140 or 112 EUR by level."""
    element = _equalisation()
    assert (element.paid_in_year, element.paid_in_month) == (2027, 11)
    assert element.yearly_by_level == {
        "A": Decimal(186),
        "B": Decimal(186),
        "1": Decimal(158),
        "2": Decimal(158),
        "3": Decimal(158),
        "4": Decimal(140),
        "5": Decimal(140),
        "6s": Decimal(112),
        "6": Decimal(112),
        "7": Decimal(112),
    }


@pytest.mark.census("turismo-federalberghi")
def test_welfare_alternative_is_140_euros() -> None:
    """Where applicable, the alternative welfare allocation is 140 EUR."""
    assert _equalisation().welfare_yearly == Decimal(140)


def _quadri_allowance(code: str) -> Allowance:
    level = next(level for level in _C.levels if level.code == code)
    return next(f for f in level.fixed_allowances if f.code == "IND_FUNZIONE_QUADRI")


@pytest.mark.census("turismo-federalberghi")
def test_quadro_a_receives_75_euro_function_allowance() -> None:
    """Quadro A receives an absorbable 75 EUR monthly function allowance."""
    allowance = _quadri_allowance("A")
    assert allowance.monthly.value_at(date(2026, 6, 1)) == Decimal(75)
    assert allowance.absorbed_by_individual_excess


@pytest.mark.census("turismo-federalberghi")
def test_quadro_b_receives_70_euro_function_allowance() -> None:
    """Quadro B receives an absorbable 70 EUR monthly function allowance."""
    allowance = _quadri_allowance("B")
    assert allowance.monthly.value_at(date(2026, 6, 1)) == Decimal(70)
    assert allowance.absorbed_by_individual_excess


@pytest.mark.census("turismo-federalberghi")
def test_seniority_has_six_three_year_steps() -> None:
    """Seniority has six three-year steps, 40.80 EUR each for level A."""
    increments = _C.parameters.seniority_increments
    if increments is None:
        pytest.fail("missing seniority increments")
    assert (increments.maximum_count, increments.cadence_months) == (6, 36)
    assert increments.amount_by_level["A"].value_at(date(2026, 6, 1)) == Decimal(
        "40.80"
    )


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("extra_months", "allowance"),
    [(False, "70.00"), (True, "20.00")],
    ids=["twelve-months", "every-month"],
)
def test_the_thirteenth_absorbs_only_what_it_pays(
    extra_months: bool, allowance: str
) -> None:
    """Art. 145: the element absorbs the allowance of the months that pay it."""
    element = IndividualElement(
        code="superminimo", monthly=Decimal(50), extra_months=extra_months
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.thirteenth(2026, 12),
            payment_date=date(2026, 12, 18),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="B",
                category=WorkerCategory.QUADRO,
                seniority=new_hire(2026),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                individual_elements=(element,),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )

    paid = sum(
        i.amount for i in result.pay_items if "IND_FUNZIONE_QUADRI" in i.item_id
    )
    assert paid == Decimal(allowance)
