"""2020 signed Art. 38 cc. 4-5, p. 64; Art. 39 c. 9, pp. 65-66.

"fino alla guarigione clinica o stabilizzazione" retains the job, not
unlimited employer pay. Chiarimento 1 p. 67 conditions the INAIL advance
on no contribution liability and guaranteed insurer reimbursement.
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
from italian_payroll_engine.absence.insured.injury_models import InjuryRules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_retention_and_wage_have_different_endpoints() -> None:
    """D January 2026 EUR 2,162.08; one 1/26 day EUR 83.16 gross.

    This is NOT a promise of that amount beyond the 3/4/5-month wage
    bands: Art. 38 c. 5 extends the *job*, not the wage, until recovery.
    """
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    assert injury.advanced_to_recovery
    assert (
        injury
        .for_worker(apprentice=False, category=WorkerCategory.OPERAIO)
        .integration_bands[1]
        .rate
        == 0
    )
    assert injury.for_worker(
        apprentice=False, category=WorkerCategory.IMPIEGATO
    ).integration_bands[1].rate == Decimal("0.6667")
    daily = Decimal("2162.08") / 26
    assert daily.quantize(Decimal("0.01")) == Decimal("83.16")
    assert (daily * (Decimal("0.6667") - Decimal("0.60"))).quantize(
        Decimal("0.01")
    ) == Decimal("5.55")
    assert daily * Decimal("0.75") > daily * Decimal("0.6667")
    words = injury.provenance.transformation
    assert words is not None
    assert "guarigione clinica o stabilizzazione" in words
    assert "guaranteed reimbursement" in words
    assert "does not extend the contractual employer top-up" in words
    assert "DPR 30 June 1965 no. 1124 arts. 66 and 68" in words


def _integration(injury_on: date, category: WorkerCategory, through: date) -> Decimal:
    """Return the employer's top-up in a month after the first three months.

    Returns:
        The amount owed after INAIL is set off against the applicable band.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            facts=PeriodFacts(events=(WorkInjuryEvent(injury_on, through),)),
            employment=Employment(
                ccnl_id="gomma-plastica-federazione-gomma-plastica",
                level_code="D" if category == WorkerCategory.IMPIEGATO else "I",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1), None),
                seniority=SeniorityFact.since(
                    date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return Decimal(str(decision.inputs["integration"]))


def test_day_ninety_and_later_with_category_setoff() -> None:
    """Art. 38 imports Art. 39: two-thirds after three months for clerks.

    D EUR 2162.08/26 = EUR 83.16/day; 60% INAIL through day 90,
    75% thereafter. Only a near-day-90 edge can leave a balance.
    """
    assert (
        _integration(date(2026, 1, 31), WorkerCategory.IMPIEGATO, date(2026, 5, 1)) == 0
    )
    assert (
        _integration(date(2026, 1, 1), WorkerCategory.IMPIEGATO, date(2026, 5, 31)) == 0
    )
    assert (
        _integration(date(2026, 1, 31), WorkerCategory.OPERAIO, date(2026, 5, 1)) == 0
    )


def test_category_selection_rejects_mixed_general_bands() -> None:
    """The operaio's zero must not replace the clerk's two-thirds target."""
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    for category, expected in (
        (WorkerCategory.IMPIEGATO, Decimal("0.6667")),
        (WorkerCategory.QUADRO, Decimal("0.6667")),
        (WorkerCategory.OPERAIO, Decimal(0)),
    ):
        bands = injury.for_worker(apprentice=False, category=category).integration_bands
        assert bands[1].rate == expected
    payload = injury.model_dump()
    payload["seniority_bands"][0]["categories"] = None
    with pytest.raises(ValueError, match="mix general and category"):
        InjuryRules.model_validate(payload)
