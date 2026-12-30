"""Annual facts and opening positions used by the IRPEF computation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.tax_credit.account.models import CreditAccount
    from italian_payroll_engine.tax_credit.foreign.inputs import ForeignTaxPaid
    from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
    from italian_payroll_engine.withholding.rules import PayPeriod


@dataclass(frozen=True, slots=True, kw_only=True)
class AnnualTaxFacts:
    """Employment, other income and deductions used to assess annual IRPEF.

    Attributes:
        eligible_work_days: Days of employment in the tax year. The work
            deduction, the ulteriore detrazione and the trattamento integrativo
            are proportioned to them ("rapportata al periodo di lavoro
            nell'anno": art. 13 c. 1 TUIR, L. 207/2024 art. 1 c. 6, D.L. 3/2020
            art. 1).
        fixed_term: Whether an employment of the year is fixed-term: the minimum
            of the art. 13 deduction is then 1,380 EUR instead of 690 (c. 1
            lett. a) TUIR), proportioned to the days.
        external_income: Reddito complessivo beyond this employment, zero when
            none is known: art. 13 TUIR, D.L. 3/2020 art. 1 c. 1 and L. 207/2024
            art. 1 c. 4, 6 and 9 read it.
        substitute_income: Pay of the year under a substitute tax, which only
            the test of the trattamento integrativo counts.
        family_deductions: Annual Art. 12 family deductions.
        art15: Art. 15 TUIR deduction of the conguaglio, zero before it.
        foreign_taxes: Foreign taxes paid, credited on the annual IRPEF; given
            on the conguaglio only.
    """

    eligible_work_days: int
    fixed_term: bool
    external_income: Decimal
    substitute_income: Decimal
    family_deductions: Decimal
    art15: Decimal
    foreign_taxes: tuple[ForeignTaxPaid, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class WithholdingPosition:
    """Period pay and slots left to settle the opening IRPEF balances.

    Attributes:
        remaining_slots: Withholding slots of the tax year not yet paid, the
            run's included; ``1`` on the conguaglio.
        period: Pay of the run as art. 23 c. 2 DPR 600/1973 withholds it before
            the last slot.
        opening_irpef_withheld: IRPEF already withheld this year.
        carried_shortfall: IRPEF of earlier runs of the tax year that their pay
            did not cover; withheld in full on this run.
        postponed_irpef: Part of ``opening_irpef_withheld`` put off on request.
    """

    remaining_slots: int
    period: PayPeriod
    opening_irpef_withheld: Decimal
    carried_shortfall: Decimal
    postponed_irpef: Decimal


@dataclass(frozen=True, slots=True, kw_only=True)
class TaxCreditPosition:
    """Opening balances and recovery plans for the employment tax credits.

    Attributes:
        opening_tratt_ytd: Trattamento integrativo already given this year: the
            conguaglio recovers what exceeds the annual one.
        recovery_plan: Recovery plan of the previous closing state, whose
            installment the run posts, or ``None`` when none is running.
        ulteriore_account: Account of the ulteriore detrazione, or ``None`` not
            to track it. On the last slot an excess above 60 EUR is deferred to
            ten installments (L. 207/2024 art. 1 c. 7).
        ulteriore_plan: Ulteriore detrazione plan opened by a conguaglio of this
            tax year, whose next installment the run posts.
        somma_paid: Somma esente the worker had this year, net of the recovered,
            ``None`` when the run does not settle it.
    """

    opening_tratt_ytd: Decimal
    recovery_plan: RecoveryPlan | None
    ulteriore_account: CreditAccount | None
    ulteriore_plan: RecoveryPlan | None
    somma_paid: Decimal | None
