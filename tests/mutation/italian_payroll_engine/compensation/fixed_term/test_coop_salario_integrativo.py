"""Cooperative agricole OTD: the salario integrativo of the second level.

CCNL of 19 July 2024, art. 60 B (PDF p. 111): "Sul salario integrativo si
applica il terzo elemento, nella stessa misura prevista al punto precedente
per il salario nazionale"; art. 66 (PDF p. 119): the TFR of the OTD "è pari
all'8,63% calcolato sull'insieme del minimo contrattuale nazionale
conglobato e del salario integrativo", also on the overtime hours of
"costanza e continuità" (PDF p. 120).  The employer states the salario
integrativo as a second-level element, territorial or company (art. 3:
"territoriale, di settore merceologico, aziendale o consortile").

Level 5, January 2026, 100 hours, salario integrativo 169.00 a month (1.00
an hour): the integrativo of the hours is 100.00, the terzo elemento base
grows by 100.00 (30.44 more), the TFR by 8.63; 10 non-occasional overtime
hours add 10 x 1.00 x 8.63% = 0.863 -> 0.86 to the overtime TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.fixed_term.rules import with_fixed_term_pay
from italian_payroll_engine.compensation.fixed_term.tfr.rules import overtime_tfr
from italian_payroll_engine.compensation.second_level.rules import (
    with_second_level_elements,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SecondLevelAgreement,
    SecondLevelElement,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_CCNL_ID = "cooperative-consorzi-agricoli"
_DAY = date(2026, 1, 15)


def _element(
    agreement: SecondLevelAgreement, *, tfr: bool = True
) -> SecondLevelElement:
    return SecondLevelElement(
        code="salario_integrativo",
        monthly=Decimal("169.00"),
        agreement=agreement,
        valid_from=date(2025, 1, 1),
        tfr_relevant=tfr,
    )


def _pay(elements: tuple[SecondLevelElement, ...]) -> dict[str, Decimal]:
    result = regular_period(
        employment=Employment(
            ccnl_id=_CCNL_ID,
            level_code="5",
            category=WorkerCategory.OPERAIO,
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=FixedTerm(),
        ),
        employer=EmployerProfile(
            headcount=Headcount(10), second_level_elements=elements
        ),
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal(100)),
    )
    return {i.item_id.removesuffix("-regular"): i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    "agreement", [SecondLevelAgreement.TERRITORIAL, SecondLevelAgreement.COMPANY]
)
def test_the_terzo_elemento_and_the_tfr_take_the_salario_integrativo(
    agreement: SecondLevelAgreement,
) -> None:
    """30.44% and 8.63% of the 100.00 of integrativo of the hours."""
    bare = _pay(())
    paid = _pay((_element(agreement),))
    assert paid["allowance_salario_integrativo_2026-01"] == Decimal("100.00")
    terzo = paid["terzo_elemento_2026-01"] - bare["terzo_elemento_2026-01"]
    assert terzo == Decimal("30.44")
    assert paid["tfr_2026-01"] - bare["tfr_2026-01"] == Decimal("8.63")


def _overtime_tfr(elements: tuple[SecondLevelElement, ...]) -> Decimal:
    ccnl = with_fixed_term_pay(load_ccnl(_CCNL_ID), WorkerCategory.OPERAIO, FixedTerm())
    ccnl = with_second_level_elements(ccnl, "5", elements, _DAY)
    events = (OvertimeEvent(_DAY, Decimal(10), non_occasional=True),)
    return overtime_tfr(ccnl, ccnl.level_by_code("5"), events, _DAY)


@pytest.mark.parametrize(
    "agreement", [SecondLevelAgreement.TERRITORIAL, SecondLevelAgreement.COMPANY]
)
def test_the_overtime_tfr_takes_the_salario_integrativo(
    agreement: SecondLevelAgreement,
) -> None:
    """Art. 66: 10 hours x 1.00 x 8.63% = 0.86 more."""
    assert _overtime_tfr((_element(agreement),)) - _overtime_tfr(()) == Decimal("0.86")


def test_an_element_outside_the_tfr_stays_out_of_the_overtime_tfr() -> None:
    """Only the TFR-relevant second-level elements join the salario."""
    company = _element(SecondLevelAgreement.COMPANY, tfr=False)
    assert _overtime_tfr((company,)) == _overtime_tfr(())


def test_a_rule_on_the_minimo_alone_leaves_the_integrativo_out() -> None:
    """Without the second level in the rule the hours count the minimo only."""
    ccnl = with_fixed_term_pay(load_ccnl(_CCNL_ID), WorkerCategory.OPERAIO, FixedTerm())
    rule = ccnl.parameters.fixed_term_pay
    assert rule is not None
    alone = rule.model_copy(update={"overtime_tfr_second_level": False})
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(update={"fixed_term_pay": alone})
        }
    )
    element = _element(SecondLevelAgreement.COMPANY)
    ccnl = with_second_level_elements(ccnl, "5", (element,), _DAY)
    events = (OvertimeEvent(_DAY, Decimal(10), non_occasional=True),)
    paid = overtime_tfr(ccnl, ccnl.level_by_code("5"), events, _DAY)

    assert paid == _overtime_tfr(())


def test_the_operai_agricoli_overtime_tfr_takes_the_provincial_wage() -> None:
    """Art. 58: 10% of the salario contrattuale, 10 hours x 1.00 x 10% = 1.00 more."""
    ccnl = with_fixed_term_pay(
        load_ccnl("operai-agricoli-florovivaisti"), WorkerCategory.OPERAIO, FixedTerm()
    )
    events = (OvertimeEvent(_DAY, Decimal(10), non_occasional=True),)
    bare = overtime_tfr(ccnl, ccnl.level_by_code("Area2"), events, _DAY)
    element = _element(SecondLevelAgreement.TERRITORIAL)
    with_element = with_second_level_elements(ccnl, "Area2", (element,), _DAY)
    level = with_element.level_by_code("Area2")
    paid = overtime_tfr(with_element, level, events, _DAY)

    assert paid - bare == Decimal("1.00")


@pytest.mark.parametrize(
    ("agreement", "territorial", "company"),
    [
        (SecondLevelAgreement.TERRITORIAL, True, False),
        (SecondLevelAgreement.COMPANY, False, True),
    ],
)
def test_the_element_is_marked_by_its_agreement(
    agreement: SecondLevelAgreement, territorial: bool, company: bool
) -> None:
    """Territorial and company elements carry the flag of their kind."""
    ccnl = with_second_level_elements(
        load_ccnl(_CCNL_ID), "5", (_element(agreement),), _DAY
    )
    (allowance,) = [
        a
        for a in ccnl.level_by_code("5").fixed_allowances
        if a.code == "salario_integrativo"
    ]
    assert (allowance.territorial, allowance.company) == (territorial, company)


def _overtime(
    elements: tuple[SecondLevelElement, ...],
    category: WorkerCategory = WorkerCategory.OPERAIO,
    level: str = "5",
) -> Decimal:
    result = regular_period(
        employment=Employment(
            ccnl_id=_CCNL_ID,
            level_code=level,
            category=category,
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(
            headcount=Headcount(10), second_level_elements=elements
        ),
        current_year=employment_only(),
        events=(OvertimeEvent(_DAY, Decimal(10)),),
    )
    return next(i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))


def test_the_operai_overtime_hour_takes_the_integrativo_not_its_maggiorazione() -> None:
    """Art. 58: 25% on the minimo; art. 60: the hour on both voci.

    10 hours of 1,635.38 / 169 x 1.25 = 120.96; the integrativo adds 1.00 an
    hour on the hour alone: 130.96.
    """
    assert _overtime(()) == Decimal("120.96")
    assert _overtime((_element(SecondLevelAgreement.COMPANY),)) == Decimal("130.96")


def test_the_impiegati_overtime_is_on_the_elements_of_art_48() -> None:
    """Art. 46: 30% on minimo, integrativo and seniority, hour and maggiorazione.

    Level 4: 10 hours of 1,719.73 / 169 x 1.30 = 132.29; the integrativo adds
    1.00 x 1.30 an hour: 145.29.
    """
    impiegato = WorkerCategory.IMPIEGATO
    assert _overtime((), impiegato, "4") == Decimal("132.29")
    company = (_element(SecondLevelAgreement.COMPANY),)
    assert _overtime(company, impiegato, "4") == Decimal("145.29")
