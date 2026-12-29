"""Area Sanità art. 17 CCNL 27.2.2026: the guaranteed minimum of the posizione.

Over 20 years as dirigente the posizione complessiva is at least 9.100 a year
over 13, 700,00 a month; the parte fissa of the incarico professionale is
6.798 a year, 522,92 a month, so the top-up is 177,08 less the parte
variabile (IndividualElement ``posizione_variabile``); none for a
non-exclusive rapporto or a non-positive evaluation.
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
    PeriodInput,
)
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2004, 1, 1)


def _guarantee(
    roles: frozenset[str], elements: tuple[IndividualElement, ...] = ()
) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="dirigenza-sanitaria-medico-veterinaria-aran",
                level_code="DIRIGENTE",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=roles,
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
        )
    )
    return {
        i.item_id.removeprefix("allowance_").split("_2026")[0].lower(): i.amount
        for i in result.pay_items
        if i.item_id.startswith("allowance_GARANZIA") and i.amount
    }


_CODE = "garanzia_posizione_professionale_oltre_20_anni"


@pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran")
@pytest.mark.parametrize(
    ("elements", "expected"),
    [
        ((), {_CODE: Decimal("177.08")}),
        (
            (IndividualElement("posizione_variabile", Decimal(100)),),
            {_CODE: Decimal("77.08")},
        ),
        ((IndividualElement("ria", Decimal(100)),), {_CODE: Decimal("177.08")}),
        ((IndividualElement("posizione_variabile", Decimal(200)),), {}),
    ],
)
def test_the_parte_variabile_absorbs_the_top_up(
    elements: tuple[IndividualElement, ...], expected: dict[str, Decimal]
) -> None:
    """Only the parte variabile counts against the minimum, down to zero."""
    assert _guarantee(frozenset({"incarico_professionale"}), elements) == expected


@pytest.mark.parametrize(
    "excluded", ["rapporto_non_esclusivo", "valutazione_non_positiva"]
)
def test_no_guarantee_without_exclusivity_or_a_positive_evaluation(
    excluded: str,
) -> None:
    """Art. 17 c. 1: 'dirigenti con rapporto esclusivo e con valutazione positiva'."""
    assert _guarantee(frozenset({"incarico_professionale", excluded})) == {}


def test_an_incarico_at_the_minimum_has_no_top_up() -> None:
    """The parte fissa of a struttura semplice is above 9.100."""
    assert _guarantee(frozenset({"incarico_ss"})) == {}


def test_absorbing_codes_need_the_absorption() -> None:
    """A narrowed absorption without ``absorbed_by_individual_excess`` is rejected."""
    with pytest.raises(ValueError, match="needs absorption"):
        Allowance.model_validate({
            "code": "X",
            "description": "x",
            "monthly": {
                "periods": [
                    {"valid_from": "2026-01-01", "valid_until": None, "value": "1"}
                ]
            },
            "absorbing_codes": ["posizione_variabile"],
        })
