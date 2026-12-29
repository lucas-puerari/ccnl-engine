"""Profiles C1 and C2 of the Portieri CCNL (signed 2025 renewal).

Tabella C (PDF p. 11) prints the monthly stipendio; art. 30 (PDF p. 32)
adds EUR 155.00 for 13 months to the C1 Quadri, absorbable; art. 127 c. 4
(PDF p. 77) sets the post-2004 scatti at EUR 23.33 (C1) and 20.00 (C2);
art. 62 c. 2 (PDF p. 48) lifts the hours limits, so no overtime band
prices their hours.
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.results import PeriodResult

_CCNL = "portieri-fabbricati-confedilizia"


def _run(
    level: str,
    facts: PeriodFacts | None = None,
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code=level,
                seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=facts or PeriodFacts(),
        )
    )


def _amount(result: PeriodResult, kind: str) -> Decimal:
    return sum(
        (item.amount for item in result.pay_items if item.kind == kind), Decimal(0)
    )


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(
    ("code", "values"),
    [
        ("C1", ("2236.10", "2280.82", "2326.44")),
        ("C2", ("2050.57", "2091.58", "2133.41")),
    ],
)
def test_printed_monthly_stipendio(code: str, values: tuple[str, str, str]) -> None:
    """Each year's monthly stipendio matches its Tabella C row."""
    level = load_ccnl(_CCNL).level_by_code(code)
    assert [level.base_salary.value_at(date(y, 3, 1)) for y in range(2026, 2029)] == [
        Decimal(v) for v in values
    ]


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(("code", "step"), [("C1", "23.33"), ("C2", "20.00")])
def test_post_2004_seniority_step(code: str, step: str) -> None:
    """Art. 127 c. 4: the post-2004 triennial step of each profile."""
    amounts = load_ccnl(_CCNL).parameters.seniority_increments.amount_by_level
    assert amounts[code].value_at(date(2026, 3, 1)) == Decimal(step)


@pytest.mark.census("portieri-fabbricati-confedilizia")
def test_c1_pays_the_function_allowance() -> None:
    """April 2026 C1: 2236.10 stipendio and 155.00 indennità di funzione."""
    result = _run("C1")
    assert _amount(result, "base_salary_earning") == Decimal("2236.10")
    assert _amount(result, "fixed_allowance_earning") == Decimal("155.00")


def test_c2_has_no_function_allowance() -> None:
    """C2 is not a Quadro: the stipendio alone."""
    result = _run("C2")
    assert _amount(result, "base_salary_earning") == Decimal("2050.57")
    assert _amount(result, "fixed_allowance_earning") == Decimal(0)


def test_absorbable_superminimo_absorbs_the_function_allowance() -> None:
    """An absorbable superminimo of 100.00 leaves 55.00 of the allowance."""
    element = IndividualElement(
        code="superminimo",
        monthly=Decimal(100),
        absorbable=True,
        as_of=date(2026, 1, 1),
    )
    result = _run("C1", elements=(element,))
    allowance = [
        item.amount
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning" and item.amount != Decimal(100)
    ]
    assert allowance == [Decimal("55.00")]


@pytest.mark.parametrize("code", ["C1", "C2"])
def test_overtime_is_not_due(code: str) -> None:
    """Art. 62 c. 2: no overtime band prices the hours of C1 and C2."""
    event = OvertimeEvent(event_date=date(2026, 4, 10), hours=Decimal(2))
    with pytest.raises(MissingRuleError, match="no first-tier percentage overtime"):
        _run(code, PeriodFacts(events=(event,)))


def test_c3_keeps_its_overtime() -> None:
    """The band restriction leaves the other profiles priced."""
    event = OvertimeEvent(event_date=date(2026, 4, 10), hours=Decimal(2))
    result = _run("C3", PeriodFacts(events=(event,)))
    assert _amount(result, "overtime_earning") > 0
