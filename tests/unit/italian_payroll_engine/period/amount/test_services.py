"""Amounts and notices returned by the monetary stage alone."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.family.inputs import (
    Dependent,
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.fund.contractual.models import ContractualRun
from italian_payroll_engine.fund.models import FundContributionBase
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.irpef.position.models import FiscalPosition
from italian_payroll_engine.irpef.prior.rules import PriorTotals
from italian_payroll_engine.irpef.services import withhold_irpef
from italian_payroll_engine.irpef.taxable.services import (
    _PdrSplit,
    taxable_income,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment
from italian_payroll_engine.period.amount.services import (
    _compute_amounts,
    _decisions,
    _issues,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import (
    amounts_input,
    variable_events,
)
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.surtax.rules import run_surtax

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput
    from italian_payroll_engine.irpef.services import _Irpef


def _input(run: PayrollRun) -> _AmountsInput:
    """Resolve the amounts input for a live-in domestic worker in December.

    Returns:
        The input with no variable events.
    """
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 24),
        run=run,
        employer=EmployerProfile(headcount=Headcount(1)),
        ccnl_id="lavoro-domestico-convivente",
        level_code="A",
        weekly_hours=WeeklyHours(Decimal(40)),
        contributable_hours=ContributableHours(Decimal(100)),
        opening_state=PeriodState.zero(),
    )
    return _amounts_input(request)


def _amounts_input(request: PeriodCalculationRequest) -> _AmountsInput:
    ctx = build_context(request, bundled_repository(), bundled_policies())
    return amounts_input(
        ctx, variable_events(ctx)[0], None, None, ivs_ceiling_applies=False
    )


@pytest.mark.parametrize(
    ("run", "paid_hours"),
    [(PayrollRun.regular(2026, 12), 100), (PayrollRun.thirteenth(2026, 12), 0)],
)
def test_household_assistance_and_tax(run: PayrollRun, paid_hours: int) -> None:
    """Domestic CCNL art. 54 charges 2 and 4 cents per paid hour, none on the 13th."""
    inp = _input(run)
    amounts, contributions, tax, recovery = _compute_amounts(inp)
    assistance = amounts.assistance
    assert assistance is not None
    assert assistance.hours == Decimal(paid_hours)
    assert assistance.employee == Decimal("0.02") * paid_hours
    assert assistance.employer == Decimal("0.04") * paid_hours
    # The household is not a withholding agent, but still accounts for INPS.
    # INPS domestic 2026: over 24 weekly hours, worker share EUR 0.31/hour.
    assert (
        contributions.employee == amounts.inps_employee == Decimal("0.31") * paid_hours
    )
    assert (
        amounts.period_irpef
        == amounts.period_surtax
        == amounts.period_tratt
        == Decimal(0)
    )
    assert tax.ordinary_tax == 0
    assert recovery is None


@pytest.mark.parametrize(
    ("contract", "level", "headcount", "code", "fact", "blocks"),
    [
        (
            "metalmeccanico-artigianato",
            "3",
            14,
            "cigs_indotto_unknown",
            "cigs_indotto",
            None,
        ),
        (
            "metalmeccanico-artigianato",
            "3",
            15,
            "cigs_indotto_unknown",
            "cigs_indotto",
            None,
        ),
        (
            "metalmeccanico-artigianato",
            "3",
            16,
            "cigs_indotto_unknown",
            "cigs_indotto",
            True,
        ),
        (
            "commercio-confcommercio",
            "4",
            4,
            "fis_reduction_unknown",
            "fis_reduction",
            True,
        ),
        (
            "commercio-confcommercio",
            "4",
            5,
            "fis_reduction_unknown",
            "fis_reduction",
            True,
        ),
        (
            "commercio-confcommercio",
            "4",
            6,
            "fis_reduction_unknown",
            "fis_reduction",
            None,
        ),
        (
            "consorzi-di-bonifica-snebi",
            "D100",
            50,
            "cuaf_exemption_unknown",
            "cuaf_exemption",
            True,
        ),
        (
            "operai-agricoli-florovivaisti",
            "Area1",
            10,
            "agricultural_zone_unknown",
            "agricultural_zone",
            True,
        ),
    ],
)
def test_applicable_inps_facts_are_blockers(
    contract: str, level: str, headcount: int, code: str, fact: str, blocks: bool | None
) -> None:
    """Surface the applicable INPS omissions, not the irrelevant ones.

    D.Lgs. 148/2015: craft indotto CIGS above 15 (art. 20), FIS reduction
    through 5 (art. 29). INPS circulars 104/2023 §2.c and 43/2026 §7 cover
    respectively reclamation consortia and agricultural work zones.
    """
    inp = _amounts_input(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=contract,
            level_code=level,
            category=WorkerCategory.OPERAIO,
            employer=EmployerProfile(headcount=Headcount(headcount)),
            opening_state=PeriodState.zero(),
        )
    )
    amounts, _, _, _ = _compute_amounts(inp)
    expected = [] if blocks is None else [(fact, blocks)]
    assert [
        (issue.fact, issue.blocks) for issue in amounts.issues if issue.code == code
    ] == expected


@pytest.mark.parametrize(
    ("start_year", "minor_child", "blocks"),
    [(2021, None, False), (2022, None, True), (2023, None, True), (2026, False, False)],
)
def test_impatriati_needs_child_status_only_in_the_five_year_window(
    start_year: int, minor_child: bool | None, blocks: bool
) -> None:
    """D.Lgs. 209/2023 art. 5: only an active regime needs the missing fact."""
    inp = _amounts_input(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            impatriati=ImpatriatiRegime(date(start_year, 1, 1), minor_child),
        )
    )
    amounts, _, _, _ = _compute_amounts(inp)
    assert [
        issue.blocks
        for issue in amounts.issues
        if issue.code == "impatriati_minor_child_unknown"
    ] == ([True] if blocks else [])


@pytest.mark.parametrize(
    ("young", "rate"), [(None, "0.02"), (False, "0.02"), (True, "0.022")]
)
def test_cometa_carries_the_open_young_member_issue(
    young: bool | None, rate: str
) -> None:
    """Cometa uses the C3 minimum; absent young status defaults to 2% and blocks."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
        opening_state=PeriodState.zero(),
        pension_fund=PensionFundEnrolment(
            "COMETA", Decimal("0.012"), tfr_to_fund=True, young_member=young
        ),
    )
    amounts, _, _, _ = _compute_amounts(_amounts_input(request))
    assert amounts.pension is not None
    # C3 table effective 1 June 2025, times the employer rate in the Cometa clause.
    assert amounts.pension.employer == (Decimal("2158.26") * Decimal(rate)).quantize(
        Decimal("0.01"), ROUND_HALF_UP
    )
    found = [
        i.blocks
        for i in amounts.issues
        if i.code == "pension_fund_young_member_unknown"
    ]
    assert found == ([True] if young is None else [])


def _member_input(*, settling: bool = True) -> _AmountsInput:
    """Resolve the last run of a Cometa member of level C3 resident in Modena.

    Returns:
        The input, with EUR 20,000 of an earlier employer when ``settling``.
    """
    inp = _amounts_input(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 12),
            payment_date=date(2026, 12, 24),
            run=PayrollRun(RunKind.TERMINATION, 12, 2026),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50)),
            opening_state=PeriodState.zero(),
            regione="IT-45",
            comune_belfiore="F257",
            employment_period=EmploymentPeriod(date(2026, 12, 1), date(2026, 12, 31)),
            pension_fund=PensionFundEnrolment(
                "COMETA", Decimal("0.012"), tfr_to_fund=True, young_member=False
            ),
        )
    )
    # The other slots of the year are taken as paid: this payment settles it.
    position = replace(inp.withholding, remaining=1, upcoming=(), settles=True)
    inp = replace(inp, withholding=position, upcoming_gross=Decimal(0))
    if not settling:
        return inp
    return replace(
        inp,
        surtax_rules=bundled_repository().load_surtax_rules(2026),
        prior=PriorTotals(taxable=Decimal(20000)),
        assistance=_input(PayrollRun.regular(2026, 12)).assistance,
        contributable_hours=Decimal(100),
    )


def test_the_agent_amounts_carry_every_figure_of_the_run() -> None:
    """C3 pay of EUR 2,211.43 settles the year, after EUR 20,000 of another employer.

    INPS is 9.49% of 2,211 (209.82) and the Cometa worker share 1.2% of the
    pay (26.54), so the run taxes 2,211.43 - 209.82 - 26.54 = 1,975.07.  With
    the 20,000 the year is 21,975.07: IRPEF 23% is 5,054.27, less 209.05 of
    work deduction and 84.93 of ulteriore detrazione, 4,760.29.
    """
    inp = _member_input()
    amounts, contributions, tax, _ = _compute_amounts(inp)
    assert amounts.monthly_gross == Decimal("2211.43")
    assert amounts.inps_employee == contributions.employee == Decimal("209.82")
    assert amounts.inps_employer == contributions.employer
    assert amounts.period_taxable == Decimal("1975.07")
    assert amounts.apart_inps == 0
    assert amounts.period_irpef == tax.ordinary_tax == Decimal("4760.29")
    assert amounts.period_tratt == tax.trattamento_integrativo == 0
    assert amounts.period_substitute_tax == 0
    assert amounts.pdr_eligible == 0
    assert amounts.projected_taxable == Decimal("1975.07")
    assert amounts.ulteriore is not None
    assert amounts.ulteriore.reason == "settled_at_conguaglio"
    assert amounts.surtax is not None
    assert {
        d.inputs["taxable_income"]
        for d in amounts.surtax.all_decisions
        if "taxable_income" in d.inputs
    } == {Decimal("21975.07")}
    assert amounts.period_surtax == amounts.surtax.due > 0
    assert amounts.prior is inp.prior
    assert amounts.pension is not None
    assert amounts.pension.employee == Decimal("26.54")
    assert amounts.assistance is not None
    assert amounts.assistance.hours == 100
    (earlier,) = (
        d for d in amounts.decisions if d.capability == "additional_irpef_base"
    )
    assert (earlier.amount, earlier.rule_version) == (Decimal(20000), "2026")
    assert amounts.decisions[-1] == amounts.surtax.all_decisions[-1]


def test_contributions_above_the_deduction_cap_ask_for_the_extra_deduction() -> None:
    """Three times the TFR base paid to Cometa exceeds the EUR 5,300 yearly cap."""
    inp = _member_input(settling=False)
    assert inp.pension is not None
    inp = replace(inp, pension=replace(inp.pension, employee_rate=Decimal(3)))
    amounts = _compute_amounts(inp)[0]
    assert amounts.issues[-1].fact == "extra_deduction"


def test_a_household_run_still_carries_the_pension_fund_of_the_worker() -> None:
    """Without withholding the worker share is still taken off the taxable pay."""
    member = _member_input(settling=False)
    inp = replace(_input(PayrollRun.regular(2026, 12)), pension=member.pension)
    amounts = _compute_amounts(inp)[0]
    assert amounts.pension is not None
    assert amounts.pension.employee > 0
    assert amounts.period_taxable == (
        amounts.monthly_gross - amounts.inps_employee - amounts.pension.employee
    )


def _irpef(inp: _AmountsInput) -> _Irpef:
    """Withhold the IRPEF of ``inp`` without any premio di risultato.

    Returns:
        The tax and the family deductions of the run.
    """
    none = _PdrSplit(Decimal(0), Decimal(0), Decimal(0))
    taxable = taxable_income(inp, Decimal(0), Decimal(0), none, None)
    return withhold_irpef(inp, taxable, Decimal(0))


def test_decisions_record_the_family_and_the_premio_di_risultato() -> None:
    """EUR 300 of premio, 200 within the cap and taxed with EUR 2 of substitute tax."""
    inp = _member_input(settling=False)
    inp = replace(
        inp,
        pdr_rules=inp.pdr_rules.model_copy(update={"ruleset": None}),
        family_deduction_rules=bundled_repository().load_family_deduction_rules(2026),
        position=FiscalPosition(family_composition=FamilyComposition()),
    )
    irpef = _irpef(inp)
    pdr = _PdrSplit(Decimal(200), Decimal(100), Decimal(2))
    decisions = _decisions(inp, pdr, irpef, run_surtax(inp, Decimal(0), Decimal(0)))
    assert irpef.family is not None
    assert decisions[0] == irpef.family.decision()
    (bonus,) = (d for d in decisions if d.capability == "bonus_pdr")
    assert (bonus.reason_code, bonus.amount) == ("substitute_tax_applied", Decimal(2))
    assert bonus.rule_version == "2026"
    assert dict(bonus.inputs) == {
        "eligible_amount": Decimal(200),
        "ordinary_amount": Decimal(100),
    }


def test_issues_of_a_run_come_from_each_open_fact_in_turn() -> None:
    """A contractual fund, a conventional base and a spouse of unknown income."""
    inp = _member_input(settling=False)
    assert _issues(inp, _irpef(inp)) == ()
    assert inp.pension is not None
    fund = inp.pension.fund.model_copy(
        update={"contribution_base": FundContributionBase.CONVENTIONAL}
    )
    owed, notice = (
        CalculationIssue(
            code, message, CalculationStatus.PROVISIONAL, cause=IssueCause.RULE
        )
        for code, message in (("fund_open", "the fund"), ("regime", "assumed"))
    )
    spouse = Dependent(
        DependentRelationship.SPOUSE, dependent_from=None, dependent_until=None
    )
    inp = replace(
        inp,
        pension=replace(inp.pension, fund=fund),
        contractual_fund=ContractualRun(issue=owed),
        public=replace(inp.public, regime_notice=notice),
        family_deduction_rules=bundled_repository().load_family_deduction_rules(2026),
        position=FiscalPosition(
            family_composition=FamilyComposition(dependents=(spouse,))
        ),
    )
    irpef = _irpef(inp)
    assert irpef.family is not None
    family = irpef.family.issues()
    assert family
    issues = _issues(inp, irpef)
    assert issues[: len(family)] == family
    codes = [issue.code for issue in issues[len(family) :]]
    assert codes == ["fund_open", "pension_fund_conventional_base_unknown", "regime"]


def test_a_public_employee_without_regime_or_asv_is_asked_both() -> None:
    """INPS rates of the public CCNL need the end-of-service regime and the ASV."""
    inp = _amounts_input(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="funzioni-centrali-aran",
            level_code="FUNZIONARI",
            employer=EmployerProfile(headcount=Headcount(100)),
            opening_state=PeriodState.zero(),
        )
    )
    inp = replace(inp, public=replace(inp.public, regime_notice=None))
    codes = [issue.code for issue in _issues(inp, _irpef(inp))]
    assert codes[-2:] == [
        "public_end_of_service_unknown",
        "public_life_insurance_unknown",
    ]


def test_no_surtax_is_due_when_the_work_deduction_takes_the_whole_irpef() -> None:
    """D.Lgs. 446/1997 art. 50 c. 2: no IRPEF due, so no surtax.

    The year taxes EUR 905.10, whose 208.17 of IRPEF is below the work
    deduction of a whole year.
    """
    inp = replace(
        _member_input(),
        monthly_gross=Decimal(1000),
        prior=PriorTotals(),
        pension=None,
        eligible_work_days=365,
    )
    amounts = _compute_amounts(inp)[0]
    assert amounts.period_irpef == 0
    assert amounts.surtax is not None
    assert {d.reason_code for d in amounts.surtax.all_decisions} == {"no_irpef_due"}
    assert amounts.period_surtax == 0
