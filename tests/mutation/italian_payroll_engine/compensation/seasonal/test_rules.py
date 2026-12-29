"""The band of an engagement and the order of the seasonal bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.seasonal.models import (
    SeasonalBand,
    SeasonalSupplement,
)
from italian_payroll_engine.compensation.seasonal.rules import (
    SEASONAL_SUPPLEMENT,
    _element,
    engagement_rate,
    seasonal_worker,
)
from italian_payroll_engine.compensation.seasonal.services import SEASONAL_RATE_UNKNOWN
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_PERIOD = EmploymentPeriod(date(2026, 7, 1))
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


def _run(
    term: date | None,
    period: EmploymentPeriod | None = _PERIOD,
    *,
    contract: FixedTerm | Permanent | None = None,
    options: dict[str, str] | None = None,
    subsector: str | None = None,
    rate: str | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=contract or FixedTerm(renewals=0, term_ends_on=term),
                employment_period=period,
                seniority=SeniorityFact.since(
                    date(2026, 7, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                subsector=subsector,
                options={"seasonal_business": "seasonal"}
                if options is None
                else options,
                seasonal_rate=None if rate is None else Decimal(rate),
            ),
            facts=PeriodFacts(),
        )
    )


def test_the_supplement_is_an_allowance_of_the_month() -> None:
    """20% of the minimum of 1,692.69 for a one-month engagement."""
    result = _run(date(2026, 7, 31))

    (item,) = (
        i
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    )
    assert (SEASONAL_SUPPLEMENT, item.amount) == (
        "MAGGIORAZIONE_STAGIONALE",
        Decimal("338.54"),
    )


@pytest.mark.parametrize(
    ("term", "period"),
    [(None, _PERIOD), (date(2026, 7, 31), None)],
    ids=["no-term", "no-period"],
)
def test_the_engagement_must_be_stated(
    term: date | None, period: EmploymentPeriod | None
) -> None:
    """The band needs the hire and the agreed term."""
    with pytest.raises(MissingRequiredFactError) as raised:
        _run(term, period)

    assert str(raised.value) == (
        "the seasonal supplement of a fixed-term worker of a seasonal "
        "business is set by the length of the engagement: state "
        "Employment.employment_period and FixedTerm.term_ends_on"
    )
    assert raised.value.feature == "base_salary"
    assert raised.value.remediation == (
        "State the hire and the agreed term of the contract."
    )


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
    ("contract", "options"),
    [(Permanent(), None), (None, {})],
    ids=["permanent", "ordinary-business"],
)
def test_no_supplement_outside_a_seasonal_fixed_term(
    contract: Permanent | None, options: dict[str, str] | None
) -> None:
    """Art. 95 is for the fixed term of a seasonal business only."""
    result = _run(date(2026, 7, 31), contract=contract, options=options)

    codes = {getattr(i, "allowance_code", None) for i in result.pay_items}
    assert SEASONAL_SUPPLEMENT not in codes


@pytest.mark.parametrize(
    ("rate", "amount"),
    [("0.25", "423.17"), ("0.10", "338.54"), ("0", "338.54")],
    ids=["better", "lower", "none"],
)
def test_a_better_territorial_rate_replaces_the_band(rate: str, amount: str) -> None:
    """Art. 95 keeps the better provincial terms: 25% of 1,692.69 over 20%."""
    result = _run(date(2026, 7, 31), rate=rate)

    paid = [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]
    assert paid == [Decimal(amount)]
    assert SEASONAL_RATE_UNKNOWN not in {i.code for i in result.issues}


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
    ("subsector", "rate", "paid"),
    [
        (None, None, True),
        ("alberghi_diurni", None, True),
        ("stabilimenti_balneari", None, False),
        ("stabilimenti_balneari", "0.25", False),
        ("stabilimenti_balneari_terza_quarta_categoria", None, False),
    ],
)
def test_the_supplement_leaves_out_the_excluded_subsectors(
    subsector: str | None, rate: str | None, *, paid: bool
) -> None:
    """Art. 240 c. 3 leaves art. 95 out for the balneari, a stated rate too."""
    result = _run(date(2026, 7, 31), subsector=subsector, rate=rate)

    codes = {getattr(i, "allowance_code", None) for i in result.pay_items}
    assert (SEASONAL_SUPPLEMENT in codes) is paid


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
