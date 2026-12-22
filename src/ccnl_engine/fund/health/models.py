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
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.employment.apprentice.inputs import Apprentice
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.inputs import FixedTerm, Permanent
from ccnl_engine.fund.health.enrolment.models import EnrolmentFee
from ccnl_engine.fund.health.fixed_term.models import FixedTermOptIn
from ccnl_engine.provenance.source.rule.models import RuleProvenance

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


class ContractualFund(BaseModel):
    """A fund the CCNL owes for every worker it covers.

    Attributes:
        code: Code the employer names in ``EmployerProfile.contractual_funds``.
        description: Name and article of the fund.
        categories: Worker categories it covers, ``None`` for all.
        levels: Level codes it covers, ``None`` for all.
        permanent_only: Whether only permanent workers are covered.
        apprentices_permanent: Whether an apprentice counts as permanent for
            ``permanent_only``, when the CCNL calls apprenticeship a contract
            "a tempo indeterminato" (Cooperative sociali art. 28).
        fixed_term_opt_in: Fixed terms a ``permanent_only`` fund enrols on
            request (``Employment.fund_opt_ins``); ``None`` for none.
        fixed_term_only: Whether only fixed-term workers are covered, at a
            rate of their own (Operai agricoli art. 7: EBAN 0.60%).
        minimum_fixed_term_months: Months a stated fixed term must reach to
            be covered (FASDA: "almeno pari a 12 mesi").
        fixed_term_months_in_year: Whether ``minimum_fixed_term_months``
            counts only the months of the fixed term within the calendar
            year of the run (Alimentari art. 74 quater: FASA for the fixed
            terms of at least nine months "nell'anno solare").
        minimum_weekly_hours: Weekly hours below which a part-timer is not
            covered (FASDA: 50% of the 38-hour week).
        excludes_probation: Whether a month that starts within the periodo
            di prova (``EmploymentPeriod.probation_until``) is not covered.
        provinces: Work provinces the fund covers alone, ISO 3166-2:IT codes
            (Commercio, Sanimpresa: Lazio); ``None`` for every province.
        group: Funds that are alternative ways to meet one obligation (the
            EBM contribution of a firm with or without an internal RLS): the
            employer names the one it pays; none owes the first's element.
        rate_allowances: Codes of the fixed allowances of the level a rate
            reads besides the base salary: the contingenza of a CCNL whose
            table lists it apart from the paga base (Commercio Art. 23,
            "paga base e contingenza").
        rate_base: ``minimum`` reads the rate on the base salary and the
            ``rate_allowances``; ``monthly_pay`` on the whole pay of the run
            (Agenti immobiliari: the EBNAIP QSC on the "retribuzione").
        employer: Employer share a month.
        reduced_employer: Employer share of a part-timer working at most
            ``reduced_up_to_weekly_hours`` a week, when the fund sets one.
        reduced_up_to_weekly_hours: Weekly hours of the reduced shares.
        employee: Worker share a month, withheld from the pay.
        reduced_employee: Worker share of a part-timer working at most
            ``reduced_up_to_weekly_hours`` a week, when the fund sets one
            (Multiservizi art. 66: ONBSI 0.25 EUR each below 20 hours).
        extra_months: Whether the shares are due on the extra months too.
        employee_deductible: Whether the worker share leaves the IRPEF base.
        inps_base_share: Share of the shares that enters the INPS base of
            the worker (a Cassa Edile fund, L. 153/1969 art. 12 c. 6: 15%),
            the worker share leaving the base in full
            (:func:`~ccnl_engine.fund.health.rules.cassa_edile_inps_delta`).
        solidarity_rate: INPS solidarity contribution the employer owes on
            its share (10% for a health fund, L. 166/1991 art. 9-bis).
        default_paid: Whether the fund is paid when the employer states no
            funds, with a notice that does not block the run, and only when
            named once the employer states them (Sanedil: posted at its
            national rate unless the employer's Cassa Edile collects it).
        on_statement: Whether the fund is posted only when the employer names
            it, with a notice when it states no funds (Commercio art. 259).
        minimum_hours: Hours a month a rate is read on at least, for a
            worker paid by the hour: the full-time hourly base of the named
            elements times the paid hours or this floor (Sanedil: "da
            versare su un minimo di 120 ore"); ``None`` for no floor.
        alternative: Elemento distinto the worker is owed when the employer
            does not pay the fund, ``None`` when the CCNL grants none.
        alternative_in: Code of the fund, or name of the group, whose element
            also stands for this one, when the CCNL owes a single element for
            several funds (Studi professionali Art. 13: 43 EUR for CADIPROF
            and EBIPRO); owed once when either is not paid.
        alternative_extra_months: Whether the element is paid on the extra
            months too (e.g. "per 14 mensilità").
        alternative_extra_payments: Payments a year the element is owed on
            beyond the monthly payments of the CCNL, each regular run paying
            a twelfth of them (Vigilanza FEDERDAT servizi fiduciari arts. 21
            and 64: "per 14 mensilità" in a section with a tredicesima only).
        alternative_tfr: Whether the element enters the TFR base.
        alternative_scaled: Whether the element follows the minimo of the
            run (part time, partial month) like the pay it belongs to;
            false when the CCNL owes it in full ("non riproporzionato").
        charged_in_month: Month (1-12, by year) the yearly amounts are charged
            whole; ``None`` charges them a twelfth a month.
        charged_in_months: Months the yearly amounts are charged in equal
            instalments (FIA, impiegati agricoli art. 42: January and June);
            empty charges them as ``charged_in_month`` says.
        enrolment_twelfths: For a fund with ``charged_in_months``: a worker
            hired after 10 January owes, in the month of hiring, as many
            twelfths as the months left after it and no instalment of that
            year, and one dismissed owes in the month of leaving the
            instalments not yet charged (FIA regulation 2025 arts. 6, 11, 15).
        enrolment_fee: Quota una tantum at the enrolment (``enrolment.rules``).
        welfare: Whether the employer amount is a welfare benefit made
            available to the worker (goods and services, outside the pay)
            rather than a contribution to a fund.
        opt_in_from: Day from which the fund covers only the worker who
            chose to pay its worker share (``Employment.fund_opt_ins``); one
            who does not leaves it, the employer share with it (Alimentari
            art. 74 quater, FASA from 1 June 2029).  It also states a fund
            every worker joins unless waiving it in writing (FIA,
            impiegati agricoli art. 42, "salvo rinuncia scritta"): the
            worker who has not waived it is named.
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
    fixed_term_months_in_year: bool = False
    minimum_weekly_hours: Decimal | None = Field(default=None, gt=0)
    excludes_probation: bool = False
    provinces: frozenset[str] | None = None
    group: str | None = None
    rate_allowances: frozenset[str] = frozenset()
    rate_base: Literal["minimum", "monthly_pay"] = "minimum"
    employer: FundAmount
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
    minimum_hours: Decimal | None = Field(default=None, gt=0)
    alternative: FundAmount | None = None
    alternative_in: str | None = None
    alternative_extra_months: bool = False
    alternative_extra_payments: int = Field(default=0, ge=0, le=2)
    alternative_tfr: bool = False
    alternative_scaled: bool = True
    charged_in_month: TimeSeries | None = None
    charged_in_months: frozenset[int] = frozenset()
    enrolment_twelfths: bool = False
    enrolment_fee: EnrolmentFee | None = None
    welfare: bool = False
    opt_in_from: date | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_instalments(self) -> Self:
        choice = self.alternative or self.alternative_in or self.group
        if (self.default_paid or self.on_statement) and choice:
            msg = f"{self.code}: a fund paid by default has no alternative or group"
            raise ValueError(msg)
        if self.charged_in_months and self.charged_in_month is not None:
            msg = f"{self.code}: state charged_in_month or charged_in_months"
            raise ValueError(msg)
        if self.enrolment_twelfths and not self.charged_in_months:
            msg = f"{self.code}: enrolment_twelfths needs charged_in_months"
            raise ValueError(msg)
        if not self.charged_in_months <= frozenset(range(1, 13)):
            msg = f"{self.code}: charged_in_months are months 1-12"
            raise ValueError(msg)
        return self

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
