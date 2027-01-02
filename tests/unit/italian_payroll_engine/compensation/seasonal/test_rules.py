"""The band of an engagement and the order of the seasonal bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.seasonal.models import (
    SeasonalBand,
    SeasonalSupplement,
)
from italian_payroll_engine.compensation.seasonal.rules import (
    SEASONAL_SUPPLEMENT,
    _element,
    engagement_rate,
    seasonal_worker,
    with_seasonal_supplement,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId

_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_RULE = SeasonalSupplement(
    bands=(
        SeasonalBand(up_to_months=1, rate=Decimal("0.20")),
        SeasonalBand(up_to_months=2, rate=Decimal("0.15")),
        SeasonalBand(rate=Decimal("0.08")),
    ),
    provenance=_SOURCE,
)


@pytest.mark.parametrize(
    ("hired", "term", "rate"),
    [
        (date(2026, 7, 1), date(2026, 7, 31), "0.20"),
        (date(2026, 7, 1), date(2026, 8, 1), "0.15"),
        (date(2026, 7, 15), date(2026, 8, 14), "0.20"),
        (date(2026, 7, 15), date(2026, 9, 14), "0.15"),
        (date(2026, 7, 15), date(2026, 9, 15), "0.08"),
        (date(2026, 1, 31), date(2026, 2, 27), "0.20"),
    ],
    ids=["one-month", "a-day-more", "mid-month", "two-months", "past-two", "february"],
)
def test_the_band_of_the_engagement(hired: date, term: date, rate: str) -> None:
    """A calendar month from the hire; a part of a month takes the next band."""
    assert engagement_rate(_RULE, hired, term) == Decimal(rate)


@pytest.mark.parametrize(
    "ceilings",
    [(1, 2), (2, 1, None), (1, None, None), (1, 1, None)],
    ids=["no-open-end", "decreasing", "two-open", "repeated"],
)
def test_bands_grow_to_an_open_end(ceilings: tuple[int | None, ...]) -> None:
    """Growing ceilings, the last open-ended, else the rule is refused."""
    bands = tuple(SeasonalBand(up_to_months=c, rate=Decimal("0.1")) for c in ceilings)
    with pytest.raises(ValidationError, match="seasonal bands"):
        SeasonalSupplement(bands=bands, provenance=_SOURCE)


@pytest.mark.parametrize(
    ("rate", "description"),
    [
        ("0.20", "Seasonal fixed-term supplement (20%)"),
        ("0.08", "Seasonal fixed-term supplement (8%)"),
    ],
    ids=["20", "8"],
)
def test_the_element_names_its_rate(rate: str, description: str) -> None:
    """The element carries the amount and names the rate of its band."""
    element = _element(Decimal("1.50"), Decimal(rate))

    assert (element.code, element.description) == (SEASONAL_SUPPLEMENT, description)
    assert element.monthly.value_at(date(2026, 7, 1)) == Decimal("1.50")


@pytest.mark.parametrize(
    ("contract", "options", "expected"),
    [
        (FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL), "seasonal", True),
        (FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL), "ordinary", False),
        (FixedTerm(naspi_exclusion=NaspiExclusion.REPLACEMENT), "seasonal", False),
        (FixedTerm(), "seasonal", False),
        (Permanent(), "seasonal", False),
    ],
    ids=["seasonal", "ordinary-business", "replacement", "not-stated", "permanent"],
)
def test_a_seasonal_worker_of_a_seasonal_business(
    contract: FixedTerm | Permanent, options: str, *, expected: bool
) -> None:
    """Art. 89: both the closing business (c. 1) and the seasonal term (c. 2)."""
    ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
    chosen = {"seasonal_business": options}
    assert seasonal_worker(ccnl, contract, chosen) is expected


@pytest.mark.parametrize(
    ("named", "subsector", "found"),
    [
        ((), None, True),
        ((), "hotels", True),
        (("bars",), "bars", True),
        (("bars",), "hotels", False),
        (("bars",), None, False),
    ],
)
def test_the_bands_of_a_sub_sector(
    named: tuple[str, ...],
    subsector: str | None,
    found: bool,
) -> None:
    """Industria turistica art. 254: the bands are of the pubblici esercizi alone."""
    rule = _RULE.model_copy(update={"band_subsectors": named})

    assert rule.bands_of(subsector) == (rule.bands if found else ())


def test_sub_sectors_need_the_bands_they_name() -> None:
    """A rule without bands cannot say whose they are."""
    with pytest.raises(ValidationError, match="band_subsectors name"):
        SeasonalSupplement(band_subsectors=("bars",), provenance=_SOURCE)


_FIPE = "pubblici-esercizi-fipe-angem"
_HIRED = date(2026, 7, 1)
_PERIOD = EmploymentPeriod(_HIRED)
_TERM = date(2026, 7, 31)
_FIXED = Allowance(
    code="fixed",
    description="cash allowance",
    monthly=TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_HIRED, valid_until=None, value=Decimal(100)),
        )
    ),
)
_CHAIN = MonthlyPayChain(Decimal(1500), Decimal(50), ((_FIXED, Decimal(100)),))


def _request(
    slug: str,
    contract: FixedTerm | Permanent,
    *,
    period: EmploymentPeriod | None = _PERIOD,
    rate: str | None = None,
    business: str = "seasonal",
    subsector: str | None = None,
) -> PeriodCalculationRequest:
    """Set a July request for a seasonal or ordinary employer.

    Returns:
        The request facts consumed by the supplement rule.
    """
    return PeriodCalculationRequest(
        ccnl_id=slug,
        level_code="4",
        period_id=PeriodId(2026, 7),
        payment_date=_TERM,
        contract_type=contract,
        employment_period=period,
        employer=EmployerProfile(
            headcount=Headcount(20),
            options={"seasonal_business": business},
            subsector=subsector,
            seasonal_rate=None if rate is None else Decimal(rate),
        ),
    )


@pytest.mark.parametrize(
    ("stated", "amount"), [("0.19", "330"), ("0.20", "330"), ("0.21", "346.50")]
)
def test_fipe_adds_the_better_of_the_band_and_the_stated_rate(
    stated: str, amount: str
) -> None:
    """Art. 95: €1650 at 20% pays €330; the higher 21% pays €346.50."""
    request = _request(_FIPE, FixedTerm(term_ends_on=_TERM), rate=stated)
    found = with_seasonal_supplement(_CHAIN, load_ccnl(_FIPE), request)
    assert (found.base, found.seniority) == (_CHAIN.base, _CHAIN.seniority)
    assert found.allowances[:-1] == _CHAIN.allowances
    allowance, paid = found.allowances[-1]
    assert allowance.code == "MAGGIORAZIONE_STAGIONALE"
    assert paid == Decimal(amount)


@pytest.mark.parametrize(
    ("contract", "business", "subsector"),
    [
        (Permanent(), "seasonal", None),
        (FixedTerm(term_ends_on=_TERM), "ordinary", None),
        (FixedTerm(term_ends_on=_TERM), "seasonal", "stabilimenti_balneari"),
    ],
)
def test_fipe_bands_do_not_apply_outside_a_covered_seasonal_fixed_term(
    contract: FixedTerm | Permanent,
    business: str,
    subsector: str | None,
) -> None:
    """Arts. 95 and 240: a stated higher rate does not extend the clause's scope."""
    request = _request(
        _FIPE, contract, rate="0.25", business=business, subsector=subsector
    )
    assert with_seasonal_supplement(_CHAIN, load_ccnl(_FIPE), request) == _CHAIN


@pytest.mark.parametrize(
    ("period", "term"), [(None, _TERM), (EmploymentPeriod(_HIRED), None)]
)
def test_fipe_requires_both_engagement_dates_to_place_the_band(
    period: EmploymentPeriod | None,
    term: date | None,
) -> None:
    """Art. 95 cannot measure the fixed term from only one of its dates."""
    request = _request(_FIPE, FixedTerm(term_ends_on=term), period=period)
    with pytest.raises(
        MissingRequiredFactError,
        match=r"state Employment\.employment_period and FixedTerm\.term_ends_on",
    ) as caught:
        with_seasonal_supplement(_CHAIN, load_ccnl(_FIPE), request)
    assert caught.value.feature == "base_salary"
    assert (
        caught.value.remediation
        == "State the hire and the agreed term of the contract."
    )
