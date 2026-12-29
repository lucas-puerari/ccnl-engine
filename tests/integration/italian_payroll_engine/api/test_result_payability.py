"""A result is payable only when every amount it exposes can be paid.

``result.is_payable`` is the one signal an integration reads to pay an
amount, and ``result.blockers`` says why not.  A result with an unknown
fact, an incomplete coverage or a known wrong amount must not be payable,
and an unknown fact must be named by its own blocker, not hidden behind an
unrelated one.  The cases the engine does not meet yet are strict ``xfail``
pinned to the assertion they break today.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FamilyComposition,
    InailCoverage,
    NaspiCase,
    NoPensionFund,
    Permanent,
    TerminationCause,
    TfrFundBalance,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.results import PUBLIC_FACTS, BlockerCode, CalculationStatus
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.integration.italian_payroll_engine.surtax.residence.builders import resident
from tests.knowledge.italian_payroll_engine.balance.builders import (
    fresh_tax_year,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_ENGINE = PayrollEngine.bundled()
_EMPLOYER = EmployerProfile(
    patron_saint_day="06-24",
    inail_rate=InailCoverage.NOT_APPLICABLE,
    provincial_pay_element=False,
    headcount=Headcount(50),
)
_METALMECCANICO = "metalmeccanico-federmeccanica"
_POSTAL_FISE = "servizi-postali-appalto-fise"
_MILAN_NO_DEPENDANT = PeriodFacts(
    regione="IT-25", comune_belfiore="F205", family_composition=FamilyComposition()
)


def _january(employment: Employment, facts: PeriodFacts | None = None) -> PeriodResult:
    """Return the January 2026 run, opening a tax year with nothing carried.

    The renewal regime on the minimo is waived
    (``RENEWAL_WAIVED``): the subject of
    these runs is another capability.

    Returns:
        The run, with no other employment of the worker in 2026.
    """
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=employment,
            employer=(
                replace(_EMPLOYER, second_level_premium=False)
                if employment.ccnl_id == _POSTAL_FISE
                else _EMPLOYER
            ),
            facts=facts or PeriodFacts(),
            opening_state=fresh_tax_year(2026),
            prior_year=RENEWAL_WAIVED,
        )
    )


def _blocker_keys(result: PeriodResult) -> set[tuple[BlockerCode, str | None, str]]:
    return {(b.code, b.feature, b.detail) for b in result.blockers}


def test_incomplete_coverage_is_not_payable() -> None:
    """Metalmeccanico C3, last month of an employment resigned on 30 January.

    The final payslip must settle the residual leave of an employment begun
    in 2020, whose balances the opening state does not hold: it applies to
    this run and is decided incomplete on the missing leave balances, so
    the report has an ``unresolved`` gap and the result is not payable.
    The TFR fund at 31 December 2025 is revalued for January (art. 2120 c.
    5 c.c.) on the January index: no gap.
    ``base_salary`` cites the signed tables: no evidence blocker.  January
    is the only payment of the employment, so the year's income is one
    month of pay and the somma esente is due on an assumed income, an
    issue that blocks on its own.  The worker resides in Alghero, so the
    surtaxes leave no gap of their own.
    """
    period = EmploymentPeriod(
        started_on=date(2020, 1, 1),
        ended_on=date(2026, 1, 30),
        ended_by=TerminationCause.RESIGNATION,
        just_cause=False,
        naspi_case=NaspiCase.ORDINARY,
    )
    result = _january(
        Employment(
            ccnl_id=_METALMECCANICO,
            level_code="C3",
            category=WorkerCategory.IMPIEGATO,
            employment_period=period,
            roles=frozenset(),
            seniority=new_hire(),
            tfr_fund=TfrFundBalance(2025, Decimal("8000.00")),
            tfr_treasury_fund=False,
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        resident(),
    )

    gaps = {gap.feature: gap.kind for gap in result.capability_report.gaps}
    blocked = {
        b.feature
        for b in result.blockers
        if b.code is BlockerCode.CAPABILITY_NOT_COMPUTED
    }
    assert [i.code for i in result.issues] == [
        "leave_history_unknown",
        "somma_esente_income_unknown",
    ]
    assert result.is_payable is False
    assert gaps == {"termination_residual_leave": "unresolved"}
    # The gap follows from its decision: one blocker per cause.
    assert blocked == set()
    assert (
        BlockerCode.MISSING_FACT,
        "termination_residual_leave",
        "leave_balances",
    ) in (_blocker_keys(result))
    assert (BlockerCode.RULE_SOURCE_WEAK, "base_salary", "assumed") not in (
        _blocker_keys(result)
    )


def test_ordinary_month_has_no_coverage_gap() -> None:
    """Metalmeccanico C3, January 2026, an ordinary month.

    No unsupported capability applies and the residence and the family are
    stated: the coverage is complete and no coverage blocker hides the
    evidence blockers that remain.  The somma esente, quoted from
    L. 207/2024 art. 1 cc. 4-5, is not one of them.
    """
    result = _january(
        Employment(
            ccnl_id=_METALMECCANICO,
            level_code="C3",
            category=WorkerCategory.IMPIEGATO,
            seniority=new_hire(),
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        _MILAN_NO_DEPENDANT,
    )

    assert result.capability_report.gaps == ()
    assert result.assurance.coverage == "complete"
    assert not any(
        b.code is BlockerCode.CAPABILITY_NOT_COMPUTED for b in result.blockers
    )
    keys = _blocker_keys(result)
    assert (BlockerCode.RULE_SOURCE_WEAK, "base_salary", "assumed") not in keys
    assert not any(feature == "somma_esente" for _code, feature, _d in keys)


def test_unknown_ivs_ceiling_eligibility_is_a_missing_fact() -> None:
    """A 200,000 EUR bonus crosses the 2026 IVS massimale of 122,295 EUR.

    Whether the massimale applies depends on the first enrolment date
    (L. 335/1995 art. 2 c. 18): it is a fact, not a default.  Without the
    contribution history neither branch is the answer: the eligibility
    decision is incomplete and the missing fact is named by its own
    blocker.  The result is already not payable for unrelated gaps, so the
    test asserts the blocker of its own fact.
    """
    employment = Employment(
        ccnl_id=_METALMECCANICO,
        level_code="C3",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    bonus = BonusEvent(event_date=date(2026, 1, 15), amount=Decimal(200_000))

    result = _january(employment, PeriodFacts(events=(bonus,)))

    (decision,) = [
        d for d in result.decisions if d.capability == "ivs_ceiling_eligibility"
    ]
    assert decision.reason_code == "required_fact_missing"
    assert decision.amount is None
    assert (BlockerCode.MISSING_FACT, "inps_employee", "contribution_history") in (
        _blocker_keys(result)
    )
    assert result.assurance.calculation is CalculationStatus.INCOMPLETE
    assert result.is_payable is False


def test_unknown_seniority_is_a_missing_fact() -> None:
    """Servizi postali appalto FISE, level 2, operaio, seniority not given.

    The CCNL grants operai one increment of 56.66 EUR after 24 months
    (Art. 35A): without the recognised seniority the increment is
    undetermined.  The seniority decision says so and carries no amount,
    the missing fact is named by its own blocker and the result is not
    payable.  The amounts shown leave the increment out: 1,650.74 base +
    63.33 + 10.33 = 1,724.40.
    """
    employment = Employment(
        ccnl_id=_POSTAL_FISE,
        level_code="2",
        category=WorkerCategory.OPERAIO,
        seniority=None,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )

    result = _january(employment)

    (decision,) = [d for d in result.decisions if d.capability == "seniority"]
    assert decision.reason_code == "required_fact_missing"
    assert decision.amount is None
    assert (BlockerCode.MISSING_FACT, "seniority", "seniority") in (
        _blocker_keys(result)
    )
    assert result.assurance.calculation is CalculationStatus.INCOMPLETE
    assert result.period_gross == Decimal("1724.40")
    assert result.is_payable is False


def _march(started_on: date) -> PeriodResult:
    """Return the March 2026 run of a C3 hired on ``started_on``.

    Returns:
        The regular run of March 2026.
    """
    employment = Employment(
        ccnl_id=_METALMECCANICO,
        level_code="C3",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(started_on=started_on),
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    year = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(year=2026, employment=employment, employer=_EMPLOYER)
    )
    (march,) = [
        result
        for result in year.period_results
        if result.run == PayrollRun.regular(2026, 3)
    ]
    return march


def test_partial_hire_month_does_not_expose_full_month_pay() -> None:
    """Metalmeccanico C3 hired on 15 March 2026 against one hired on 1 March.

    Seventeen of the thirty-one days of March cannot be paid as a full
    month.  The CCNL daily quota is one twenty-sixth: 15 March 2026 is a
    Sunday, 16-21, 23-28, 30 and 31 March are 14 payable days, so the run
    pays 2,158.26 x 14 / 26 = 1,162.14.
    """
    full_month = _march(date(2026, 3, 1))
    partial_month = _march(date(2026, 3, 15))

    assert full_month.period_gross == Decimal("2158.26")
    assert partial_month.period_gross == Decimal("1162.14")


def test_unknown_surtax_table_is_not_an_amount() -> None:
    """A Belfiore code without a 2026 table: the surtax is undetermined.

    The decision carries no amount rather than zero, and the result is not
    payable for that capability, whatever the other blockers.
    """
    employment = Employment(
        ccnl_id=_METALMECCANICO,
        level_code="C3",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )

    result = _january(employment, PeriodFacts(comune_belfiore="Z999"))

    (decision,) = [
        d for d in result.decisions if d.capability == "addizionale_comunale"
    ]
    assert decision.amount is None
    assert (
        BlockerCode.CALCULATION_ISSUE,
        "addizionale_comunale",
        decision.reason_code,
    ) in _blocker_keys(result)
    assert result.is_payable is False


def test_unknown_family_is_not_an_empty_family() -> None:
    """Metalmeccanico C3, January 2026, resident in Milan.

    Left unknown, the family cannot rule out the art. 12 TUIR deductions:
    the result names the requirement; an empty ``FamilyComposition``
    states that there is no dependant and resolves it.
    """
    employment = Employment(
        ccnl_id=_METALMECCANICO,
        level_code="C3",
        category=WorkerCategory.IMPIEGATO,
        seniority=new_hire(),
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    resident = PeriodFacts(regione="IT-25", comune_belfiore="F205")
    unresolved = (
        BlockerCode.REQUIREMENT_UNRESOLVED,
        "family_deductions",
        "facts.family_composition",
    )

    assert unresolved in _blocker_keys(_january(employment, resident))
    assert unresolved not in _blocker_keys(_january(employment, _MILAN_NO_DEPENDANT))


def test_household_employer_needs_no_residence() -> None:
    """Lavoro domestico B, January 2026, residence and family left unknown.

    A household employer is not a withholding agent (art. 23 c. 1 DPR
    600/1973): it decides that no surtax and no deduction is due, so the
    unknown residence and family leave no requirement unresolved.
    """
    result = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 28),
            employment=Employment(
                ccnl_id="lavoro-domestico-non-convivente",
                level_code="B",
                seniority=new_hire(),
                weekly_hours=WeeklyHours(Decimal(25)),
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                inail_rate=InailCoverage.NOT_APPLICABLE,
                provincial_pay_element=False,
                headcount=Headcount(1),
            ),
            facts=PeriodFacts(contributable_hours=ContributableHours(Decimal(108))),
        )
    )

    assert result.capability_report.unresolved == ()
    assert BlockerCode.REQUIREMENT_UNRESOLVED not in {b.code for b in result.blockers}


def test_each_missing_fact_is_one_blocker_naming_its_field() -> None:
    """A minimal request reports each missing fact once, with its public field.

    The capability the fact leaves open is the feature, unless the fact
    concerns the whole run (the opening state); the remediation names the
    field of the request to fill.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 12),
            payment_date=date(2026, 12, 20),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(
                inail_rate=InailCoverage.NOT_APPLICABLE, headcount=Headcount(50)
            ),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="F205"),
        )
    )
    keys = _blocker_keys(result)
    missing = [b for b in result.blockers if b.code is BlockerCode.MISSING_FACT]

    assert len(keys) == len(result.blockers)
    assert len({b.detail for b in missing}) == len(missing) >= 8
    for blocker in missing:
        assert blocker.feature is not None or blocker.detail == "opening_state"
        assert PUBLIC_FACTS[blocker.detail] in blocker.remediation
        assert not any(
            b.feature == blocker.feature
            and b.code
            in {BlockerCode.CALCULATION_ISSUE, BlockerCode.CAPABILITY_NOT_COMPUTED}
            for b in result.blockers
        )
