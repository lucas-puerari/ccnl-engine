"""An apprentice paid on another level keeps the elements of the run.

Sistemazioni idraulico-forestali operai art. 7 (FLAI text 2021-2024, pp.
31-33): the apprentice to O2 is paid at O1 for 20 months.  The salario
integrativo regionale of the employer (169.00, every level), the worker's
individual elements and the provincial allowances belong to the level the
chain is built on, not only to the destination: O1 1325.73 + 169.00 =
1494.73 (O1 qualified with the same element), then O2 1436.16 + 169.00.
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
    PeriodResult,
)
from italian_payroll_engine.compensation.second_level.inputs import (
    SecondLevelAgreement,
    SecondLevelElement,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 1, 1)
_SIR = SecondLevelElement(
    code="salario_integrativo_regionale",
    monthly=Decimal("169.00"),
    agreement=SecondLevelAgreement.TERRITORIAL,
    valid_from=_HIRED,
)


def _run(
    contract: Permanent | Apprentice,
    level: str,
    *,
    elements: tuple[SecondLevelElement, ...] = (_SIR,),
    individual: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="sistemazioni-idraulico-forestali-operai",
                level_code=level,
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                individual_elements=individual,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), second_level_elements=elements
            ),
        )
    )


@pytest.mark.parametrize(
    ("months", "gross"),
    [(0, Decimal("1494.73")), (19, Decimal("1494.73")), (20, Decimal("1605.16"))],
)
def test_the_underclass_apprentice_keeps_the_regional_wage(
    months: int, gross: Decimal
) -> None:
    """O1 + SIR for 20 months, then O2 + SIR: as the qualified worker of O1."""
    result = _run(Apprentice(months_elapsed=months), "O2")
    assert result.period_gross == gross
    assert _run(Permanent(), "O1").period_gross == Decimal("1494.73")


def test_the_underclass_apprentice_keeps_the_individual_element() -> None:
    """A superminimo of 100.00 is the worker's own: 1325.73 + 100.00."""
    superminimo = IndividualElement("superminimo", Decimal(100))
    result = _run(
        Apprentice(months_elapsed=0), "O2", elements=(), individual=(superminimo,)
    )
    assert result.period_gross == Decimal("1425.73")


def _listed(*levels: str) -> SecondLevelElement:
    return SecondLevelElement(
        code="premio",
        monthly=Decimal(50),
        agreement=SecondLevelAgreement.COMPANY,
        valid_from=_HIRED,
        levels=levels,
    )


@pytest.mark.parametrize("levels", [("O1",), ("O2",), ("O1", "O2")])
def test_a_listed_element_of_either_level_is_paid(levels: tuple[str, ...]) -> None:
    """Listed for the paid or the destination level: paid (worker-favourable)."""
    result = _run(Apprentice(months_elapsed=0), "O2", elements=(_listed(*levels),))
    assert result.period_gross == Decimal("1375.73")
    (decision,) = [d for d in result.decisions if d.inputs.get("element") == "premio"]
    assert decision.amount == Decimal(50)


def test_an_element_of_another_level_is_not_paid() -> None:
    """Listed for O3: neither the destination O2 nor the paid O1."""
    result = _run(Apprentice(months_elapsed=0), "O2", elements=(_listed("O3"),))
    assert result.period_gross == Decimal("1325.73")
    assert not [d for d in result.decisions if d.inputs.get("element") == "premio"]


def test_a_qualified_worker_takes_only_the_elements_of_its_level() -> None:
    """O1 qualified: an element of O2 only is not paid, one of O1 is."""
    assert _run(Permanent(), "O1", elements=(_listed("O2"),)).period_gross == (
        Decimal("1325.73")
    )
    assert _run(Permanent(), "O1", elements=(_listed("O1"),)).period_gross == (
        Decimal("1375.73")
    )
