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

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.fixed_term.rules import with_fixed_term_pay
from italian_payroll_engine.compensation.fixed_term.tfr.rules import overtime_tfr
from italian_payroll_engine.compensation.second_level.rules import (
    with_second_level_elements,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    FixedTerm,
    SecondLevelAgreement,
    SecondLevelElement,
    WorkerCategory,
)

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
