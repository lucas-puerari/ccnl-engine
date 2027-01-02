"""All PayItem variants and the discriminated-union PayItem type."""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated, Literal

from pydantic import Field

from italian_payroll_engine.pay_item.base.models import PayItemBase
from italian_payroll_engine.pay_item.presence.models import PresenceWorkEarning
from italian_payroll_engine.pay_item.severance.models import (
    DeathMonthBalanceItem,
    OwnershipChangeItem,
    ResignationIndemnityItem,
    TfrAccrualItem,
    TfrAdvanceItem,
    TfrSettlementItem,
)

__all__ = [
    "AbsenceDeduction",
    "AbsenceIntegrationItem",
    "BaseSalaryEarning",
    "BonusEarning",
    "ContractRenewalArrears",
    "EmployeeWithholdingItem",
    "EmployerContributionItem",
    "ExtraMonthEarning",
    "FixedAllowanceEarning",
    "FixedTermIndemnityItem",
    "FringeBenefitItem",
    "HourlyPercentageEarning",
    "LeaveSettlementItem",
    "LoyaltyPremiumEarning",
    "MaternityItem",
    "NightHolidayShiftEarning",
    "NoticeIndemnityItem",
    "OneOffEarning",
    "OvertimeEarning",
    "PayItem",
    "ProductivityBonusEarning",
    "PublicTfrReduction",
    "RaccordoElementEarning",
    "SeniorityEarning",
    "SicknessInpsItem",
    "SicknessItem",
    "TaxCreditItem",
    "TaxRefundItem",
    "TfrAccrualItem",
    "TfrAdvanceItem",
    "TfrSettlementItem",
    "WelfareItem",
    "WorkInjuryItem",
]


class BaseSalaryEarning(PayItemBase):
    """Monthly base salary at the contracted CCNL table rate."""

    kind: Literal["base_salary_earning"] = "base_salary_earning"


class FixedAllowanceEarning(PayItemBase):
    """Fixed monthly allowance (indennità fissa) from the CCNL."""

    kind: Literal["fixed_allowance_earning"] = "fixed_allowance_earning"
    allowance_code: str = ""


class LoyaltyPremiumEarning(PayItemBase):
    """Annual loyalty premium, excluded from extra-month pay."""

    kind: Literal["loyalty_premium_earning"] = "loyalty_premium_earning"


class SeniorityEarning(PayItemBase):
    """Seniority increment (scatto di anzianità)."""

    kind: Literal["seniority_earning"] = "seniority_earning"
    seniority_count: int = 0


class OvertimeEarning(PayItemBase):
    """Overtime supplement (straordinario / supplementare)."""

    kind: Literal["overtime_earning"] = "overtime_earning"
    hours: Decimal = Field(default=Decimal(0), ge=Decimal(0))


class NightHolidayShiftEarning(PayItemBase):
    """Night, holiday or shift supplement."""

    kind: Literal["night_holiday_shift_earning"] = "night_holiday_shift_earning"
    hours: Decimal = Field(default=Decimal(0), ge=Decimal(0))


class BonusEarning(PayItemBase):
    """One-time bonus payment (una tantum, gratifica), or a sales commission.

    The family allowance and the income support of a bilateral fund are sums the
    employer pays for a third party.
    """

    kind: Literal[
        "bonus_earning",
        "commission_earning",
        "family_allowance_earning",
        "bilateral_income_support_earning",
    ] = "bonus_earning"


class ProductivityBonusEarning(PayItemBase):
    """Productivity bonus (PdR — premio di risultato)."""

    kind: Literal["productivity_bonus_earning"] = "productivity_bonus_earning"


class ContractRenewalArrears(PayItemBase):
    """Arrears from a CCNL contract renewal (arretrati contrattuali)."""

    kind: Literal["contract_renewal_arrears"] = "contract_renewal_arrears"


class OneOffEarning(PayItemBase):
    """Any one-off payment not covered by a more specific variant."""

    kind: Literal["one_off_earning"] = "one_off_earning"


class ExtraMonthEarning(PayItemBase):
    """Extra-month contractual payment: tredicesima (13) or quattordicesima (14)."""

    kind: Literal["extra_month_earning"] = "extra_month_earning"
    month_number: int = Field(ge=13, le=14)


class RaccordoElementEarning(PayItemBase):
    """Elemento di Raccordo Contrattuale paid with the tredicesima."""

    kind: Literal["raccordo_element_earning"] = "raccordo_element_earning"


class HourlyPercentageEarning(PayItemBase):
    """Percentage of the hourly elements on the ordinary hours worked.

    The riposi annui paid with the pay, or the ferie and gratifica
    natalizia the employer accrues with the Cassa Edile (CCNL edilizia,
    Art. 5 and 18): a gross earning of the worker either way.
    """

    kind: Literal["hourly_percentage_earning"] = "hourly_percentage_earning"


class PublicTfrReduction(PayItemBase):
    """Reduction of the gross of a public employee under the TFR at INPS.

    DPCM 20 dicembre 1999 art. 1 c. 3: the gross is reduced by the 2.50%
    contribution the worker no longer pays; a negative amount.
    """

    kind: Literal["public_tfr_reduction"] = "public_tfr_reduction"


class FringeBenefitItem(PayItemBase):
    """Non-cash fringe benefit (auto, insurance, etc.).

    ``threshold_annual`` is the applicable exemption (L. 207/2024 art. 1
    c. 390: EUR 1,000 or EUR 2,000 with a dependent child). ``ytd_total``
    includes this benefit; ``taxable_amount`` may include earlier exempt pay.
    """

    kind: Literal["fringe_benefit_item"] = "fringe_benefit_item"
    threshold_annual: Decimal = Field(default=Decimal(0), ge=Decimal(0))
    ytd_total: Decimal = Field(default=Decimal(0), ge=Decimal(0))
    taxable_amount: Decimal = Field(default=Decimal(0), ge=Decimal(0))


class StandbyEarning(PayItemBase):
    """Standby pay at the CCNL rates, or an intermittent availability allowance."""

    kind: Literal["standby_earning", "availability_earning"] = "standby_earning"


class TravelAllowanceItem(PayItemBase):
    """Cash travel allowance with exempt and taxable amounts.

    ``exempt_amount`` is below the art. 51 c. 5 TUIR daily cap;
    ``taxable_amount`` exceeds it and enters IRPEF and INPS.
    """

    kind: Literal["travel_allowance_item"] = "travel_allowance_item"
    exempt_amount: Decimal = Field(default=Decimal(0), ge=Decimal(0))
    taxable_amount: Decimal = Field(default=Decimal(0), ge=Decimal(0))


class WelfareItem(PayItemBase):
    """Welfare / flexible benefit (buoni pasto, rimborsi welfare)."""

    kind: Literal["welfare_item"] = "welfare_item"


class AbsenceDeduction(PayItemBase):
    """Deduction for unpaid absence days."""

    kind: Literal["absence_deduction"] = "absence_deduction"
    absence_days: Decimal = Field(ge=Decimal(0))


class LeaveSettlementItem(PayItemBase):
    """Settlement or accrual of paid leave (ferie / permessi)."""

    kind: Literal["leave_settlement_item"] = "leave_settlement_item"


class SicknessItem(PayItemBase):
    """Sick-pay integration or deduction (malattia)."""

    kind: Literal["sickness_item"] = "sickness_item"
    sick_days: Decimal = Field(ge=Decimal(0))


class SicknessInpsItem(PayItemBase):
    """INPS sickness indemnity the employer advances (indennità di malattia)."""

    kind: Literal["sickness_inps_item"] = "sickness_inps_item"
    sick_days: Decimal = Field(ge=Decimal(0))


class MaternityItem(PayItemBase):
    """Maternity leave indemnity (maternità INPS)."""

    kind: Literal["maternity_item"] = "maternity_item"
    absence_days: Decimal = Field(default=Decimal(0), ge=Decimal(0))


class WorkInjuryItem(PayItemBase):
    """Work-injury indemnity (infortunio INAIL)."""

    kind: Literal["work_injury_item"] = "work_injury_item"
    absence_days: Decimal = Field(default=Decimal(0), ge=Decimal(0))


class AbsenceIntegrationItem(PayItemBase):
    """Employer pay of an insured absence: the CCNL top-up, the waiting period."""

    kind: Literal["absence_integration_item"] = "absence_integration_item"
    absence_days: Decimal = Field(default=Decimal(0), ge=Decimal(0))


class EmployeeWithholdingItem(PayItemBase):
    """Employee withholding (ritenuta personale a carico dipendente)."""

    kind: Literal["employee_withholding_item"] = "employee_withholding_item"


class EmployerContributionItem(PayItemBase):
    """Employer social contribution entry (INPS, INAIL, fund)."""

    kind: Literal["employer_contribution_item"] = "employer_contribution_item"


class NoticeIndemnityItem(PayItemBase):
    """Indemnity of the notice not given (indennità sostitutiva del preavviso)."""

    kind: Literal["notice_indemnity_item"] = "notice_indemnity_item"


class FixedTermIndemnityItem(PayItemBase):
    """Pay left to the term of a fixed-term contract ended before it."""

    kind: Literal["fixed_term_indemnity_item"] = "fixed_term_indemnity_item"


class TaxCreditItem(PayItemBase):
    """Tax credit applied to IRPEF (detrazione lavoro, familiare, ecc.)."""

    kind: Literal["tax_credit_item"] = "tax_credit_item"


class TaxRefundItem(PayItemBase):
    """Tax returned to the worker by the conguaglio: IRPEF or surtax."""

    kind: Literal["tax_refund_item"] = "tax_refund_item"


PayItem = Annotated[
    BaseSalaryEarning
    | FixedAllowanceEarning
    | LoyaltyPremiumEarning
    | SeniorityEarning
    | OvertimeEarning
    | NightHolidayShiftEarning
    | BonusEarning
    | ProductivityBonusEarning
    | ContractRenewalArrears
    | OneOffEarning
    | ExtraMonthEarning
    | RaccordoElementEarning
    | HourlyPercentageEarning
    | PublicTfrReduction
    | FringeBenefitItem
    | PresenceWorkEarning
    | StandbyEarning
    | TravelAllowanceItem
    | WelfareItem
    | AbsenceDeduction
    | LeaveSettlementItem
    | SicknessItem
    | SicknessInpsItem
    | MaternityItem
    | WorkInjuryItem
    | AbsenceIntegrationItem
    | EmployeeWithholdingItem
    | EmployerContributionItem
    | NoticeIndemnityItem
    | FixedTermIndemnityItem
    | DeathMonthBalanceItem
    | OwnershipChangeItem
    | ResignationIndemnityItem
    | TfrAccrualItem
    | TfrSettlementItem
    | TfrAdvanceItem
    | TaxCreditItem
    | TaxRefundItem,
    Field(discriminator="kind"),
]
"""Discriminated union of all supported pay-item variants."""
