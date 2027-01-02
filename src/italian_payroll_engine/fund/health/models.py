"""Health and bilateral funds a CCNL owes for every worker, or their element.

Many CCNLs oblige the employer to pay a health fund (Fondo Est, FAST,
mètaSalute, Cadiprof) or a bilateral body (EBT, EBNT, Ebipro) for every
worker, and grant the worker of an employer that does not an elemento
distinto della retribuzione instead.  The employer states which funds it
pays (``EmployerProfile.contractual_funds``); the CCNL gives the amounts.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.fund.health.coverage.models import FundScope, RateBase
from italian_payroll_engine.fund.health.enrolment.models import EnrolmentFee
from italian_payroll_engine.fund.health.fixed_term.models import FixedTermOptIn
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "ContractualFund",
    "FundAmount",
    "cassa_edile_share",
    "check_share",
]


def check_share(series: TimeSeries | None) -> None:
    """Reject a share of the INPS base outside 0 and 1.

    Raises:
        ValueError: When a period of ``series`` has a value below 0 or above 1.
    """
    if series is None:
        return
    for period in series.periods:
        if period.value is not None and not 0 <= period.value <= 1:
            msg = f"an INPS base share is within 0 and 1, not {period.value}"
            raise ValueError(msg)


def cassa_edile_share(series: TimeSeries | None, day: date) -> Decimal:
    """Return the share of the Cassa Edile sums in the INPS base on ``day``.

    Returns:
        Zero without a series (no Cassa Edile), else its value on ``day``.
    """
    return Decimal(0) if series is None else series.value_at(day)


class FundAmount(BaseModel):
    """A monthly amount: fixed, yearly, a rate of the minimo, or a sum.

    Attributes:
        monthly: Fixed amount a month, in EUR.
        annual: Fixed amount a year, in EUR, charged a twelfth a month.
        rate: Fraction of the monthly minimo the run pays (paga base and
            contingenza, as the CCNL table gives them), with the allowances
            the fund names in ``rate_allowances``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    monthly: TimeSeries | None = None
    annual: TimeSeries | None = None
    rate: TimeSeries | None = None

    @model_validator(mode="after")
    def _check_some(self) -> Self:
        if self.monthly is None and self.annual is None and self.rate is None:
            msg = "a fund amount needs a monthly or annual amount or a rate"
            raise ValueError(msg)
        return self


class FrozenFundMinimum(BaseModel):
    """Dated historical table used in place of the ordinary fund minimum."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    effective_from: date
    monthly_by_level: dict[str, Annotated[Decimal, Field(gt=0)]]
    provenance: RuleProvenance

    def paid_amount(
        self, day: date, level: str, current: Decimal, paid: Decimal
    ) -> Decimal:
        """Replace the minimum while retaining the fraction actually paid.

        Returns:
            The scaled historical minimum where stated and effective; otherwise
            the paid minimum as-is.
        """
        if day < self.effective_from or not current:
            return paid
        return self.monthly_by_level.get(level, current) * (paid / current)


class ContractualFund(FundScope):
    """A fund the CCNL owes for every worker it covers.

    Attributes:
        code: Code the employer names in ``EmployerProfile.contractual_funds``.
        description: Name and article of the fund.
        categories: Worker categories it covers, ``None`` for all.
        levels: Level codes it covers, ``None`` for all.
        permanent_only: Whether only permanent workers are covered.
        apprentices_permanent: Whether an apprentice counts as permanent, when
            the CCNL calls it "a tempo indeterminato" (Cooperative sociali 28).
        fixed_term_opt_in: Fixed terms a ``permanent_only`` fund enrols on
            request (``Employment.fund_opt_ins``); ``None`` for none.
        fixed_term_only: Whether only fixed terms are covered (EBAN 0.60%).
        minimum_fixed_term_months: Months a fixed term must reach (FASDA: 12).
        fixed_term_over_months: Whether to exceed them (EASI: "superiore a 12").
        fixed_term_months_in_year: Whether those count in the year of the run (FASA).
        minimum_weekly_hours: Weekly hours a part-timer must reach (FASDA: 19).
        excludes_probation: Whether a month starting in the prova is left out.
        provinces: The only ISO 3166-2:IT work provinces, ``None`` for all.
        group: Funds that are alternative ways to meet one obligation (the
            EBM contribution of a firm with or without an internal RLS): the
            employer names the one it pays; none owes the first's element.
        rate_allowances: Codes of the allowances a rate reads besides the base.
        rate_base: ``minimum`` (base salary and ``rate_allowances``),
            ``monthly_pay``, ``listed_pay`` or ``inps_pay`` (rules).
        frozen_minimum: Optional historical minimum for the ``minimum`` base.
        employer: Employer share a month; ``None`` when the CCNL prints none.
        reduced_employer: Share of the workers of ``reduced.rules``.
        reduced_up_to_weekly_hours: Weekly hours of the reduced shares.
        employee: Worker share a month, withheld from the pay.
        reduced_employee: Worker share at those hours (Multiservizi art. 66).
        extra_months: Whether the extra months owe the shares too.
        employee_deductible: Whether the worker share leaves the IRPEF base.
        inps_base_share: Share of the shares that enters the INPS base of
            the worker (a Cassa Edile fund, L. 153/1969 art. 12 c. 6: 15%),
            the worker share leaving the base in full
            (:func:`.rules.cassa_edile_inps_delta`).
        solidarity_rate: INPS solidarity contribution on the employer share (10%
            for a health fund, L. 166/1991 art. 9-bis).
        default_paid: Whether the fund is paid when the employer states no
            funds, with a notice, and only when named once it states them
            (Sanedil: unless the Cassa Edile collects it).  The ``alternative`` of
            such a fund is owed once the employer states funds without it.
        on_statement: Whether only naming it posts the fund (Commercio art. 259).
        regular_only: Whether only a regular payroll can post the fund, even
            when other runs have the same competence month.
        minimum_hours: Hours a month a rate is read on at least, for a worker paid
            by the hour, on the full-time hourly base (Sanedil: 120); ``None``: none.
        alternative: Elemento distinto the worker is owed when the employer
            does not pay the fund, ``None`` when the CCNL grants none.
        alternative_in: Code of the fund, or name of the group, whose single
            element also stands for this one (Studi professionali Art. 13: 43
            EUR for CADIPROF and EBIPRO); owed once when either is not paid.
        alternative_extra_months: Whether the extra months pay the element.
        alternative_extra_payments: Payments beyond the monthly ones, a twelfth on each
            regular run (Vigilanza FEDERDAT 21, 64), or on the 13th if in the pay.
        alternative_tfr: Whether the element enters the TFR base.
        alternative_scaled: Whether the element follows the minimo of the run
            (part time, partial month); false when the text wants it whole.
        alternative_short_terms: The clause that owes the element also to the fixed
            terms too short for the fund, which only an employer that does not
            pay it then owes something (Alimentari art. 74 bis: "a ciascun
            lavoratore").
        alternative_in_pay: Whether the element is of the retribuzione di fatto
            (Commercio art. 106), in the overtime too (Terme art. 77 VIII).
        charged_in_month: Month (1-12, by year; 0: none) the yearly amounts
            are charged whole; ``None`` for a twelfth a month.
        charged_in_months: Months of their equal instalments (FIA: January, June).
        late_entry_whole: Whether who is hired, or passes the prova, after
            ``charged_in_month`` has the year whole in that month.
        leaver_whole: Whether who leaves before it has the year whole at the end.
        prior_year_staff: Whether a worker hired in the year is left out.
        first_day_staff: Whether only staff in force on 1 January owe the annual share.
        enrolment_twelfths: For a fund with ``charged_in_months``: a worker
            hired after 10 January owes, in the month of hiring, a twelfth for
            each month left after it and no instalment of that year; one dismissed
            owes at the end those not yet charged (FIA regulation arts. 6, 11, 15).
        enrolment_fee: Quota una tantum at the enrolment (``enrolment.rules``).
        first_year_whole_from: Day from which an enrolment is charged the year at
            once, the worker's share whole (``first_year.rules``); ``None``: never.
        welfare: Whether the employer amount is a welfare benefit (goods and
            services, outside the pay), not a contribution to a fund.
        opt_in_from: Day from which the fund covers only the worker who chose
            to pay its worker share (``Employment.fund_opt_ins``; Alimentari art.
            74 quater, FASA from 1 June 2029); also a fund joined unless waived in
            writing (FIA, art. 42): who has not waived it is named.
        default_opt_in: Treat an unstated worker choice as participation;
            an explicitly empty ``fund_opt_ins`` records a withdrawal (ABI art. 22).
        default_opt_out: Treat an unstated choice as no enrolment, with a notice,
            when the worker joins by a request (Legno art. 57 bis, ALTEA).
        charged_on_thirteenth: A yearly amount due only on the separate
            thirteenth run, not the regular December payroll (ABI art. 22).
        suspended_in_unpaid_leave: Whether a month of unpaid leave owes it none.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    description: str
    categories: frozenset[WorkerCategory] | None = None
    levels: frozenset[str] | None = None
    permanent_only: bool = False
    apprentices_permanent: bool = False
    fixed_term_opt_in: FixedTermOptIn | None = None
    fixed_term_only: bool = False
    minimum_fixed_term_months: int | None = Field(default=None, ge=1)
    fixed_term_over_months: bool = False
    fixed_term_months_in_year: bool = False
    minimum_weekly_hours: Decimal | None = Field(default=None, gt=0)
    excludes_probation: bool = False
    provinces: frozenset[str] | None = None
    group: str | None = None
    rate_allowances: frozenset[str] = frozenset()
    rate_base: RateBase = "minimum"
    frozen_minimum: FrozenFundMinimum | None = None
    employer: FundAmount | None = None
    reduced_employer: FundAmount | None = None
    reduced_up_to_weekly_hours: Decimal | None = Field(default=None, gt=0)
    employee: FundAmount | None = None
    reduced_employee: FundAmount | None = None
    extra_months: bool = False
    employee_deductible: bool = False
    inps_base_share: Decimal = Field(default=Decimal(0), ge=0, le=1)
    solidarity_rate: Decimal = Field(default=Decimal(0), ge=0, lt=1)
    default_paid: bool = False
    on_statement: bool = False
    regular_only: bool = False
    minimum_hours: Decimal | None = Field(default=None, gt=0)
    alternative: FundAmount | None = None
    alternative_in: str | None = None
    alternative_extra_months: bool = False
    alternative_extra_payments: int = Field(default=0, ge=0, le=2)
    alternative_tfr: bool = False
    alternative_scaled: bool = True
    alternative_in_pay: bool = False
    alternative_short_terms: RuleProvenance | None = None
    charged_in_month: TimeSeries | None = None
    charged_in_months: frozenset[int] = frozenset()
    late_entry_whole: bool = False
    leaver_whole: bool = False
    prior_year_staff: bool = False
    first_day_staff: bool = False
    enrolment_twelfths: bool = False
    enrolment_fee: EnrolmentFee | None = None
    first_year_whole_from: date | None = None
    welfare: bool = False
    opt_in_from: date | None = None
    default_opt_in: bool = False
    default_opt_out: bool = False
    charged_on_thirteenth: bool = False
    suspended_in_unpaid_leave: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_instalments(self) -> Self:
        shared = any((self.alternative_in, self.group))
        element = self.alternative is not None
        yearly, months = self.charged_yearly, self.charged_in_months
        whole_first = self.first_year_whole_from is not None
        refused = {
            "a fund paid by default has no alternative_in or group": self.default_paid
            and shared,
            "a fund on_statement has no alternative or group": self.on_statement
            and (shared or element),
            "a fund without a measure is posted on_statement": self.employer is None
            and not self.on_statement,
            "state charged_in_month or charged_in_months": bool(months)
            and self.charged_in_month is not None,
            "prior_year_staff needs a fund charged yearly": self.prior_year_staff
            and not yearly,
            "first_day_staff needs a fund charged yearly": self.first_day_staff
            and not yearly,
            "first_year_whole_from is of a fund charged monthly": whole_first
            and yearly,
            "late_entry_whole needs charged_in_month": self.late_entry_whole
            and self.charged_in_month is None,
            "leaver_whole needs late_entry_whole": self.leaver_whole
            and not self.late_entry_whole,
            "enrolment_twelfths needs charged_in_months": self.enrolment_twelfths
            and not months,
            "default_opt_out needs opt_in_from, without default_opt_in": (
                self.default_opt_out
                and (self.opt_in_from is None or self.default_opt_in)
            ),
            "charged_in_months are months 1-12": not months <= frozenset(range(1, 13)),
        }
        self._refuse(refused)
        return self

    @model_validator(mode="after")
    def _check_alternative(self) -> Self:
        own = self.alternative is not None and not self.alternative_in_pay
        refused = {
            "alternative_in_pay needs an alternative": self.alternative_in_pay
            and self.alternative is None,
            "alternative_short_terms needs an alternative of its own": (
                self.alternative_short_terms is not None and not own
            ),
        }
        self._refuse(refused)
        return self

    def _refuse(self, refused: dict[str, bool]) -> None:
        if why := next((text for text, wrong in refused.items() if wrong), None):
            msg = f"{self.code}: {why}"
            raise ValueError(msg)

    @property
    def charged_yearly(self) -> bool:
        """Whether the yearly amounts are charged in named months only."""
        return bool(self.charged_in_months) or self.charged_in_month is not None

    @property
    def yearly_parts(self) -> Decimal:
        """Parts the yearly amounts are split in: one per month charged."""
        if self.charged_in_months:
            return Decimal(len(self.charged_in_months))
        return Decimal(1 if self.charged_in_month is not None else 12)

    def charged_on(self, day: date) -> bool | None:
        """Whether the yearly amounts are charged in the month of ``day``.

        Returns:
            ``None`` for a fund charged every month; otherwise whether the
            month is one charged, false before the first year
            ``charged_in_month`` names.
        """
        if self.charged_in_months:
            return day.month in self.charged_in_months
        if self.charged_in_month is None:
            return None
        period = self.charged_in_month.period_at(day)
        return period is not None and period.value == day.month

    def element_share(self, *, extra_run: bool) -> Decimal:
        """Return the share of the monthly element a run pays.

        Returns:
            On an extra month, 1 when the element is paid on it, else 0; on
            a regular run, 1 plus a twelfth of each payment of
            ``alternative_extra_payments``.
        """
        if extra_run:
            return Decimal(1 if self.alternative_extra_months else 0)
        return 1 + Decimal(self.alternative_extra_payments) / 12

    def excludes_contract(self, contract_type: object) -> bool:
        """Whether the fund leaves out a worker on ``contract_type``.

        Returns:
            True when only permanent workers are covered and the contract is
            neither permanent nor an apprenticeship the fund counts as such,
            or when only fixed-term workers are covered and the contract is
            not a fixed term.
        """
        if self.fixed_term_only and not isinstance(contract_type, FixedTerm):
            return True
        covered = (
            (Permanent, Apprentice) if self.apprentices_permanent else (Permanent,)
        )
        return self.permanent_only and not isinstance(contract_type, covered)
