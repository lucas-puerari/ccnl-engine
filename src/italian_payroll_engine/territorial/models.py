"""Provincial tables of a CCNL: the elements a Cassa or a provincial agreement sets.

A file of ``knowledge/territorial/<family>/`` is one table: the provinces it
covers (a Cassa Edile may cover several, e.g. Milano, Lodi and Monza), the
elements it sets and their sources.  ``PeriodFacts.work_province`` selects
the table of a CCNL whose ``CCNLMeta.territorial_family`` names the family;
a yearly renewal is a period appended to the series of each element.
"""

from __future__ import annotations

from datetime import date  # noqa: TC003
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries  # noqa: TC001
from italian_payroll_engine.employment.category.models import WorkerCategory  # noqa: TC001
from italian_payroll_engine.fund.health.floor.models import FundFloor  # noqa: TC001
from italian_payroll_engine.provenance.source.models import SourceDocument  # noqa: TC001
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001
from italian_payroll_engine.territorial.percentage.models import CountedAllowance  # noqa: TC001

__all__ = ["CallerStated", "ElementKind", "TerritorialElement", "TerritorialTable"]

#: What an element is: an allowance per hour paid, per month, per day of
#: presence, or a contribution rate of a provincial fund (Cassa Edile, APE).
ElementKind = Literal[
    "hourly_allowance", "monthly_allowance", "daily_allowance", "fund_rate"
]
_ALLOWANCES = frozenset({"hourly_allowance", "monthly_allowance", "daily_allowance"})
#: Allowances paid as elements of the level, which a percentage base reads.
_PAY_ALLOWANCES = frozenset({"hourly_allowance", "monthly_allowance"})
#: ISO 3166-2:IT code of a province: ``IT-`` and the two-letter sigla.
ProvinceCode = Annotated[str, StringConstraints(pattern=r"^IT-[A-Z]{2}$")]


class TerritorialElement(BaseModel):
    """One element of a provincial table.

    Attributes:
        code: Lower snake code, unique in the table for a category (``its``,
            ``evr``, ``cassa_edile``); the code of the allowance or fund the
            run pays.
        description: Name of the element and the clause that sets it.
        kind: What the element is (:data:`ElementKind`).
        categories: Worker categories it applies to, ``None`` for all.
        amount_by_level: Amount of each level code of the CCNL, for an
            allowance that varies by level; a level it does not list is not
            owed the element.
        value: Amount of every level, for an allowance that does not vary.
        month_hours_cap: Hours of a month an hourly allowance is paid for at
            most (EVR of CCNL edilizia industria art. 38: "per un massimo di
            173"); ``None`` pays every hour.
        employer_rate: Employer share of a fund, a fraction of the minimo of
            the run and of the ``rate_allowances``.
        employee_rate: Worker share of a fund, withheld from the pay.
        rate_allowances: Codes of the allowances of the level a fund rate
            reads besides the base salary (``CONTINGENZA``, ``EDR``, ``its``);
            an hourly allowance counts with the amount the run pays on the
            hours stated.
        rate_individual: Whether a fund rate reads the individual elements of
            the worker too, as a base of the "paga base di fatto" does.
        floor: The least employer share of a fund for each worker and month.
        tfr_relevant: Whether an allowance enters the TFR base.
        percentage_base: Whether an allowance joins the base of the hourly
            percentages of the CCNL that count territorial elements
            (``HourlyPercentage.include_territorial``): the indennità
            territoriale di settore of CCNL edilizia art. 24 point 3, not
            an EVR, which has no incidence on any institute (art. 12).
        hourly_percentage_bases: Codes of specific hourly percentages that
            include the allowance without treating it as a general base element.
        extra_months: Whether a monthly allowance is paid on the extra
            months too, and a fund rate charged on them.
        apprenticeship_pct_relevant: Whether the apprenticeship percentage
            reduces an allowance, ``None`` when the source does not say.
        day_kind: Days a daily allowance is paid on: days at work
            (``PeriodFacts.presence_days``) or at the site
            (``PeriodFacts.site_presence_days``).
        absence_day_divisor: Days of the month a monthly allowance paid on
            the days worked is divided into: it loses one of them for each
            day of absence the clause does not count as worked
            (:mod:`~italian_payroll_engine.territorial.absence.rules`; 26 for the ERT of
            the CCRL Veneto panificazione, maintainer decision of 2026-12-06);
            ``None`` pays it whole.  An allowance with a divisor is left out
            of the daily quota of an absence, which would deduct it again.
        inps_base_share: Share of a fund rate in the INPS base when its Cassa
            states one other than the CCNL's
            (``CCNLParameters.cassa_edile_inps_base_share``); ``None`` takes
            the CCNL's.
        solidarity_rate: INPS solidarity contribution the employer owes on
            the employer share of a fund rate (L. 166/1991 art. 9-bis).
        provenance: Source of the element; a period may carry its own.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    description: str = Field(min_length=1)
    kind: ElementKind
    categories: frozenset[WorkerCategory] | None = Field(None, min_length=1)
    amount_by_level: dict[str, TimeSeries] | None = Field(None, min_length=1)
    value: TimeSeries | None = None
    month_hours_cap: int | None = Field(None, ge=1)
    employer_rate: TimeSeries | None = None
    employee_rate: TimeSeries | None = None
    rate_allowances: frozenset[str] = frozenset()
    rate_individual: bool = False
    floor: FundFloor | None = None
    tfr_relevant: bool = True
    percentage_base: bool = False
    hourly_percentage_bases: tuple[str, ...] = ()
    extra_months: bool = False
    apprenticeship_pct_relevant: bool | None = None
    day_kind: Literal["work", "site"] = "work"
    absence_day_divisor: int | None = Field(None, ge=1)
    inps_base_share: Decimal | None = Field(None, ge=0, le=1)
    solidarity_rate: Decimal = Field(Decimal(0), ge=0, lt=1)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_kind(self) -> Self:
        amounts = (self.amount_by_level is not None) + (self.value is not None)
        rates = self.employer_rate, self.employee_rate, self.rate_allowances
        if self.kind in _ALLOWANCES:
            if amounts != 1:
                msg = f"{self.code}: an allowance states amount_by_level or value"
                raise ValueError(msg)
            if any(rates) or self.inps_base_share is not None or self.solidarity_rate:
                msg = f"{self.code}: an allowance states no fund rate"
                raise ValueError(msg)
        elif amounts or self.employer_rate is None:
            msg = f"{self.code}: a fund rate states employer_rate and no amount"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_terms(self) -> Self:
        if (self.percentage_base or self.hourly_percentage_bases) and (
            self.kind not in _PAY_ALLOWANCES
        ):
            msg = f"{self.code}: only a pay allowance joins the percentage base"
            raise ValueError(msg)
        if self.month_hours_cap is not None and self.kind != "hourly_allowance":
            msg = f"{self.code}: only an hourly allowance has a cap of hours"
            raise ValueError(msg)
        if self.absence_day_divisor is not None and self.kind != "monthly_allowance":
            msg = f"{self.code}: only a monthly allowance loses days of absence"
            raise ValueError(msg)
        if self.kind == "daily_allowance" and self.extra_months:
            msg = f"{self.code}: a daily allowance is not paid on extra months"
            raise ValueError(msg)
        return self

    def amount_for(self, level_code: str) -> TimeSeries | None:
        """Return the amounts of an allowance for ``level_code``.

        Returns:
            ``value``, or the amounts of the level; ``None`` when the
            element lists levels and not this one.
        """
        if self.amount_by_level is None:
            return self.value
        return self.amount_by_level.get(level_code)

    def applies_to(self, category: WorkerCategory | None) -> bool | None:
        """Whether the element applies to a worker of ``category``.

        Returns:
            ``True`` or ``False``; ``None`` when the element is restricted
            to categories and the category is unknown.
        """
        if self.categories is None:
            return True
        if category is None:
            return None
        return category in self.categories


class CallerStated(BaseModel):
    """A provincial element no signed document states, stated by the employer.

    Attributes:
        code: Code the employer states the element with
            (``SecondLevelElement.code``).
        categories: Worker categories it is owed to; ``None`` for all.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str = Field(pattern=r"^[a-z][a-z0-9_]*$")
    categories: frozenset[WorkerCategory] | None = Field(None, min_length=1)


class TerritorialTable(BaseModel):
    """The provincial table of a family for the provinces it covers.

    Attributes:
        family: Family slug, the folder of the file and the
            ``CCNLMeta.territorial_family`` of the CCNLs that read it.
        provinces: ISO 3166-2:IT codes of the provinces it covers.
        description: Name of the Cassa or the agreement and its CCNL.
        checked_on: Day the values were last checked against the sources.
        sources: Documents the values come from.
        elements: Elements the table sets.
        caller_stated: Elements of the province no signed document read
            states an amount of: the employer states them, and a run that
            does not is noticed.
        counted_allowances: Fixed allowances of the CCNL the province counts in
            its hourly percentages beyond those the CCNL names.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    family: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")
    provinces: frozenset[ProvinceCode] = Field(min_length=1)
    description: str = Field(min_length=1)
    checked_on: date
    sources: tuple[SourceDocument, ...] = Field(min_length=1)
    elements: tuple[TerritorialElement, ...] = Field(min_length=1)
    caller_stated: tuple[CallerStated, ...] = ()
    counted_allowances: tuple[CountedAllowance, ...] = ()

    @model_validator(mode="after")
    def _check_table(self) -> Self:
        for index, element in enumerate(self.elements):
            for other in self.elements[:index]:
                if other.code == element.code and not _disjoint(other, element):
                    msg = f"element {element.code} is repeated for a category"
                    raise ValueError(msg)
        return self


def _disjoint(first: TerritorialElement, second: TerritorialElement) -> bool:
    """Whether two elements of one code cover no category in common.

    Returns:
        True when both name categories and share none.
    """
    if first.categories is None or second.categories is None:
        return False
    return not first.categories & second.categories
