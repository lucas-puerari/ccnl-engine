"""Inputs and outputs of the amounts of one run."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.additional_ivs.rules import (
    AdditionalIvsPosition,
)
from italian_payroll_engine.fund.contractual.models import ContractualRun
from italian_payroll_engine.irpef.position.models import FiscalPosition
from italian_payroll_engine.irpef.prior.rules import PriorTotals
from italian_payroll_engine.irpef.rules import DAYS_IN_YEAR
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.surtax.rules import RunSurtax
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun

if TYPE_CHECKING:
    from italian_payroll_engine.balance.cash.models import TaxCashState
    from italian_payroll_engine.contribution.exemption.social.services import (
        SocialRelief,
    )
    from italian_payroll_engine.contribution.occupational_fund.models import (
        OccupationalFund,
    )
    from italian_payroll_engine.contribution.special_fund.models import (
        SpecialPensionFund,
    )
    from italian_payroll_engine.contribution.tfr.services import TfrAccrual
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
    from italian_payroll_engine.employment.inputs import (
        Apprentice,
        FixedTerm,
        Permanent,
    )
    from italian_payroll_engine.family.models import FamilyDeductionRules
    from italian_payroll_engine.fund.assistance.rules import (
        AssistanceContribution,
        AssistanceTerms,
    )
    from italian_payroll_engine.fund.solidarity.models import SolidarityFund
    from italian_payroll_engine.pension_fund.rules import (
        PensionContribution,
        PensionFundTerms,
    )
    from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
    from italian_payroll_engine.sector.models import YearRules
    from italian_payroll_engine.surtax.models import SurtaxRules
    from italian_payroll_engine.surtax.obligation.models import SurtaxObligation
    from italian_payroll_engine.tax_credit.foreign.inputs import ForeignTaxPaid
    from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
    from italian_payroll_engine.tax_credit.ulteriore_detrazione.rules import (
        UlterioreSettlement,
    )
    from italian_payroll_engine.variable_pay.models import PdRRules
    from italian_payroll_engine.withholding.schedule.models import WithholdingPosition


@dataclass(frozen=True)
class PublicTerms:
    """What the contributions of a public employee to INPS depend on.

    Attributes:
        end_of_service: End-of-service regime (TFS, TFR at INPS or at the
            employer), ``None`` when not resolved.
        tfr_only_pay: Pay counted for TFR but not for common contributions
            or the former TFS gross reduction, before this run's absences.
        tfr_only_lost: The part of that pay removed by this run's absences.
        regime_notice: The assumption or administrator notice, if any.
        life_insurance: Whether the Assicurazione Sociale Vita is owed,
            ``None`` when neither the employer nor the CCNL states it.
        enam_stipendio: Stipendio of a teacher who owes the ENAM, ``None``
            when none is owed.
        special_fund: Special pension fund of the CCNL, ``None`` when
            the worker is in the FPLD.
        uplift_excluded: Pay of the run in the allowances the fund leaves
            out of its uplift.
    """

    end_of_service: PublicEndOfService | None = None
    tfr_only_pay: Decimal = Decimal(0)
    regime_notice: CalculationIssue | None = None
    life_insurance: bool | None = None
    enam_stipendio: Decimal | None = None
    special_fund: SpecialPensionFund | None = None
    uplift_excluded: Decimal = Decimal(0)
    tfr_only_lost: Decimal = Decimal(0)


@dataclass(frozen=True)
class _AmountsInput:
    """Everything the amounts of one run are computed from.

    ``upcoming_gross`` is the recurring gross of the withholding slots still
    to come, zero on the last slot; ``upcoming_elements`` the elementi
    distinti a fund owes in place of its contribution on those slots, and
    ``upcoming_substitute`` the renewal increment they pay under the 5%
    substitute tax, which stays out of the ordinary taxable.
    ``substitute_pay`` is the pay of this run taxed at 5% or 15% (L. 199/2025
    art. 1 cc. 7 and 10).
    ``eligible_work_days`` are the days of employment in the tax year the
    deductions are proportioned to: the union of the employments the tax
    cash state paid in it, the run's included.
    ``fixed_term_in_year`` tells whether one of them is fixed-term, which
    sets the art. 13 c. 1 lett. a) TUIR minimum at 1,380 EUR.
    ``period_days`` are the days of the pay period of a regular run, zero
    for any other run.  ``fpls_days`` are the FPLS days of a fixed term
    under the sickness and maternity ceiling, ``None`` outside it.
    ``event_separate_base`` is the part of ``event_irpef_base`` withheld
    apart from the pay of the period (art. 23 c. 2 lett. b) DPR 600/1973),
    and so is the whole of an
    :attr:`additional_month` run.  ``event_apart_inps_base`` is the part
    of ``event_inps_base`` taxed apart (art. 17 TUIR): its employee
    contributions are no deduction of the ordinary taxable.
    ``event_figurative_pay`` is the pay a public employee lost in a leave, in
    the base of the credit and life insurance contributions.
    ``recovery_plan`` is the installment recovery opened in this tax year,
    if one is running, ``ulteriore_plan`` the ulteriore detrazione plan
    opened by a conguaglio of this tax year.  ``installment_run`` tells
    whether the run is the last of the employment, which defers nothing and
    settles every running plan, or an adjustment run.
    ``withholding_agent`` is false for an employer that withholds no tax
    (see :mod:`~italian_payroll_engine.withholding.agent.rules`).
    ``pension`` holds the rates of the pension fund the worker is enrolled
    in, ``None`` when not enrolled; ``contractual_fund`` the contribution
    the CCNL owes a fund for every worker.  ``conguaglio`` is true on the run that
    settles the tax year: its last withholding slot, or the last run of the
    employment.  ``surtax_obligations`` is the surtax determined by an
    earlier conguaglio still to withhold; ``run_month`` and ``run_kind``
    place the run in the installment windows.
    ``foreign_taxes`` are credited on the conguaglio only; ``position`` is the
    residence, family and income of the tax year of the worker.
    ``impatriati`` is the regime of art. 5 D.Lgs. 209/2023 the worker requested.
    ``deferred_irpef`` is the IRPEF a conguaglio of this tax year deferred
    on written request: it counts as withheld when the balance is settled
    again.  ``additional_ivs`` is the position of the run toward the
    additional 1% IVS of its competence year.  ``tfr_treasury_fund`` says
    whether the TFR not paid to a pension fund goes to the Fondo Tesoreria,
    ``None`` when not known.  ``assistance`` holds the rates of the
    contractual assistance contribution, ``None`` when the CCNL charges
    none.  ``in_kind`` is the value of the benefits the
    pay chain provides in kind, which enters the TFR base only.
    ``inps_minimum`` is the minimum INPS base of
    the run (:mod:`~italian_payroll_engine.contribution.minimum_base.rules`), ``None``
    when none is determined.  ``solidarity_fixed`` is the fixed employer
    amount of the solidarity fund the run owes for the worker
    (:func:`~italian_payroll_engine.fund.solidarity.coverage.rules.permanent_amount`).
    """

    monthly_gross: Decimal
    in_kind: Decimal
    event_inps_base: Decimal
    event_tfr_base: Decimal
    event_irpef_base: Decimal
    event_substitute_base: Decimal
    opening: TaxCashState
    ytd_inps_base: Decimal
    withholding: WithholdingPosition
    upcoming_gross: Decimal
    rules: YearRules
    contract_type: Permanent | FixedTerm | Apprentice
    category: WorkerCategory | None
    pdr_rules: PdRRules
    ivs_ceiling_applies: bool
    inps_minimum: Decimal | None = None
    surtax_rules: SurtaxRules | None = None
    position: FiscalPosition = field(default_factory=FiscalPosition)
    family_deduction_rules: FamilyDeductionRules | None = None
    impatriati: ImpatriatiRegime | None = None
    weekly_hours: Decimal | None = None
    contributable_hours: Decimal | None = None
    domestic_hourly_rate: Decimal | None = None
    eligible_work_days: int = DAYS_IN_YEAR
    fixed_term_in_year: bool = False
    extra_tfr_quota: Decimal = Decimal(0)
    period_days: int = 0
    fpls_days: Decimal | None = None
    event_separate_base: Decimal = Decimal(0)
    event_apart_inps_base: Decimal = Decimal(0)
    event_figurative_pay: Decimal = Decimal(0)
    recovery_plan: RecoveryPlan | None = None
    ulteriore_plan: RecoveryPlan | None = None
    installment_run: InstallmentRun = field(default_factory=InstallmentRun)
    withholding_agent: bool = True
    pension: PensionFundTerms | None = None
    contractual_fund: ContractualRun = field(default_factory=ContractualRun)
    conguaglio: bool = False
    surtax_obligations: tuple[SurtaxObligation, ...] = ()
    run_month: int = 1
    run_kind: RunKind = RunKind.REGULAR
    foreign_taxes: tuple[ForeignTaxPaid, ...] = ()
    deferred_irpef: Decimal = Decimal(0)
    prior: PriorTotals = field(default_factory=PriorTotals)
    additional_ivs: AdditionalIvsPosition = field(default_factory=AdditionalIvsPosition)
    tfr_treasury_fund: bool | None = None
    assistance: AssistanceTerms | None = None
    tfr_excluded: Decimal = Decimal(0)
    public: PublicTerms = field(default_factory=PublicTerms)
    solidarity_fund: SolidarityFund | None = None
    occupational_fund: OccupationalFund | None = None
    occupational_pension_fraction: Decimal = Decimal(1)
    solidarity_fixed: Decimal = Decimal(0)
    sick_pay_regime: str | None = None
    mother_cap: Decimal | None = None
    social_relief: SocialRelief | None = None
    upcoming_elements: Decimal = Decimal(0)
    upcoming_substitute: Decimal = Decimal(0)
    substitute_pay: Decimal = Decimal(0)
    home_pension_ern_base: Decimal | None = None
    home_pension_employer_rate: Decimal | None = None
    home_pension_tfr_amount: Decimal | None = None

    @property
    def tfr_pay(self) -> Decimal:
        """TFR base of the run, the excluded allowances left out.

        The gross, the benefits in kind and the events entering the TFR,
        less the allowances the CCNL leaves out of it.
        """
        return (
            self.monthly_gross + self.in_kind + self.event_tfr_base - self.tfr_excluded
        )

    @property
    def regular_run(self) -> bool:
        """Whether the run pays a regular month."""
        return self.run_kind is RunKind.REGULAR

    @property
    def additional_month(self) -> bool:
        """Whether the run pays a tredicesima or a quattordicesima."""
        return self.run_kind in {RunKind.THIRTEENTH, RunKind.FOURTEENTH}


@dataclass(frozen=True)
class _PeriodAmounts:
    """Computed monetary amounts passed to pay-item and ledger builders.

    Does not include period_gross, period_net or period_employer_cost: those
    are derived from the ledger after all entries are posted.  ``surtax``
    carries what the run withholds and determines of the surtax, whose
    total before the pay cap is ``surtax.due`` and after it
    ``period_surtax``;
    ``decisions`` holds every tax decision of the run, the surtax ones last.
    ``projected_taxable`` is the annual taxable income the IRPEF of the run
    was computed on; ``None`` when not recorded.  ``ulteriore`` is what
    the run recognized or recovered of the ulteriore detrazione.
    ``pension`` holds the pension fund contributions of the run, ``None``
    when the worker is not enrolled.  ``issues`` are those of the
    capabilities computed here: the family deductions and the TFR.
    ``tfr`` holds the art. 2120 c.c. quota and the additional IVS
    deducted from it.  ``assistance`` is the contractual assistance
    contribution of the run, ``None`` when the CCNL charges none.
    """

    monthly_gross: Decimal
    inps_employee: Decimal
    inps_employer: Decimal
    tfr: TfrAccrual
    period_irpef: Decimal
    period_tratt: Decimal
    period_surtax: Decimal
    period_taxable: Decimal
    period_substitute_tax: Decimal
    pdr_eligible: Decimal
    surtax: RunSurtax = field(default_factory=RunSurtax)
    decisions: tuple[CalculationDecision, ...] = ()
    projected_taxable: Decimal | None = None
    ulteriore: UlterioreSettlement | None = None
    pension: PensionContribution | None = None
    issues: tuple[CalculationIssue, ...] = ()
    assistance: AssistanceContribution | None = None
    apart_inps: Decimal = Decimal(0)
    prior_irpef_withheld: Decimal = Decimal(0)
    prior_trattamento_paid: Decimal = Decimal(0)
