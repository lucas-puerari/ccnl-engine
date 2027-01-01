"""Hand oracle: the INPS position of Poste Italiane (Fondo di quiescenza ex IPOST).

Industria rates above 50 employees, impiegati: IVS 23.81, CUAF 0.68, NASpI
1.61, CIGO 2.00, CIGS 0.60, Fondo garanzia 0.20, maternita 0.46 (29.36).
The fund of the Gruppo Poste replaces CIGO and CIGS (circ. 95/2015 p. 10:
0.333 employer, 0.167 worker, permanent staff only), the ex IPOST IVS
replaces the FPLD one (circ. 35/2011 p. 3: 23.80 and 8.85) and the
capogruppo owes no CUAF (msg. 3193/2020 p. 2): employer non-IVS 29.36 -
23.81 - 0.68 - 2.60 + 0.333 = 2.603, worker non-IVS 0.167.  A fixed term
owes neither the fund nor the CIGS: employer non-IVS 2.27 plus the NASpI
surcharge 1.40, worker none.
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
from italian_payroll_engine.contribution.special_fund.services import (
    ASSISTANCE_EMPLOYEE,
    UPLIFT_EMPLOYEE,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 1, 1)
_RIA = IndividualElement(code="legacy_ria", monthly=Decimal("50.00"))


def _run(
    contract: Permanent | FixedTerm,
    year: int = 2026,
    *,
    individual: tuple[IndividualElement, ...] = (),
    events: tuple[OvertimeEvent, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 6),
            payment_date=date(year, 6, 27),
            employment=Employment(
                ccnl_id="poste-italiane-k700",
                level_code="C",
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                category=WorkerCategory.IMPIEGATO,
                individual_elements=individual,
            ),
            employer=EmployerProfile(headcount=Headcount(5000)),
            facts=PeriodFacts(events=events),
        )
    )


def _rates(result: PeriodResult) -> dict[str, Decimal]:
    return {c.name: c.rate for c in result.contribution_breakdown.components}


@pytest.mark.parametrize("year", [2026, 2027])
def test_the_ex_ipost_rates_of_a_permanent_worker(year: int) -> None:
    """IVS of the fund, no CUAF, the group fund, uplift, credit, assistance."""
    rates = _rates(_run(Permanent(), year))
    assert rates["ivs_employee"] == Decimal("0.0885")
    assert rates["ivs_employer"] == Decimal("0.2380")
    assert rates["non_ivs_employee"] == Decimal("0.00167")
    assert rates["non_ivs_employer"] == Decimal("0.02603")
    assert rates["credit_employee"] == Decimal("0.0035")
    assert rates[UPLIFT_EMPLOYEE] == Decimal("0.0885")
    assert rates[ASSISTANCE_EMPLOYEE] == Decimal("0.0040")


def test_a_fixed_term_owes_no_fund_and_no_cigs() -> None:
    """Employer non-IVS 2.27 plus the NASpI surcharge, worker none."""
    contract = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)
    rates = _rates(_run(contract))
    assert "non_ivs_employee" not in rates
    assert rates["non_ivs_employer"] == Decimal("0.0367")


def test_the_ria_enters_the_overtime_hour() -> None:
    """Art. 74: the individual elements in the hour, not in a maggiorazione."""
    overtime = OvertimeEvent(event_date=date(2026, 6, 10), hours=Decimal(2))
    without = _run(Permanent(), events=(overtime,))
    with_ria = _run(Permanent(), individual=(_RIA,), events=(overtime,))
    assert with_ria.period_gross - without.period_gross > Decimal("50.00")


def test_the_uplift_leaves_the_contingenza_out() -> None:
    """Level C: 18% of the fixed pay less the contingenza of 524.86 (as IIS)."""
    result = _run(Permanent())
    bases = {c.name: c.base for c in result.contribution_breakdown.components}
    raised = (result.period_gross - Decimal("524.86")) * Decimal("0.18")
    assert bases[UPLIFT_EMPLOYEE] == raised.quantize(Decimal("0.01"))
    assert bases[ASSISTANCE_EMPLOYEE] == (
        result.period_gross * Decimal("0.9115") * Decimal("0.80")
    ).quantize(Decimal("0.01"))
