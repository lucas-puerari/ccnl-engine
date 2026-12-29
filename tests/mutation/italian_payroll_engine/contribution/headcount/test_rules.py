"""Apprentice rates resolved for a headcount, with the wage-integration shares."""

from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.contribution.headcount.models import (
    ApprenticeRawRates,
    InpsRawRates,
)
from italian_payroll_engine.contribution.headcount.rules import (
    _resolve_apprentice,
    _resolve_inps,
)
from italian_payroll_engine.contribution.rate.models import ApprenticeRates, InpsRates
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

_RAW: dict[str, Any] = {
    "employee_rate": "0.0584",
    "employee_ivs_rate": "0.0584",
    "employer_rate": "0.1161",
    "employer_ivs_rate": "0.1000",
    "small_firm_max_employees": 9,
    "small_firm_employer_rate_months_0_11": "0.0311",
    "small_firm_employer_ivs_rate_months_0_11": "0.0150",
    "small_firm_employer_rate_months_12_23": "0.0461",
    "small_firm_employer_ivs_rate_months_12_23": "0.0300",
}
#: CIGO 1.70% up to 50, 2.00% above; CIGS 0.60% / 0.30% above 15.
_INDUSTRIA_SHARES: list[dict[str, Any]] = [
    {"max_employees": 15, "employer_rate": "0.0170", "employee_rate": "0"},
    {"max_employees": 50, "employer_rate": "0.0230", "employee_rate": "0.0030"},
    {"max_employees": None, "employer_rate": "0.0260", "employee_rate": "0.0030"},
]


def _raw(shares: list[dict[str, Any]]) -> ApprenticeRawRates:
    return ApprenticeRawRates.model_validate({**_RAW, "headcount_shares": shares})


def test_without_shares_the_statutory_rates_apply() -> None:
    """A sector with no share keeps 11.61% and 5.84%."""
    rates = _resolve_apprentice(_raw([]), 20)
    assert rates.employer_rate_months_0_11 == Decimal("0.1161")
    assert rates.employer_rate_after == Decimal("0.1161")
    assert rates.employee_rate == Decimal("0.0584")


@pytest.mark.parametrize(
    ("headcount", "first", "second", "after", "employee"),
    [
        (9, "0.0481", "0.0631", "0.1331", "0.0584"),
        (15, "0.1331", "0.1331", "0.1331", "0.0584"),
        (16, "0.1391", "0.1391", "0.1391", "0.0614"),
        (51, "0.1421", "0.1421", "0.1421", "0.0614"),
    ],
)
def test_the_share_of_the_headcount_is_added_to_every_period(
    headcount: int, first: str, second: str, after: str, employee: str
) -> None:
    """The share rides on the reduced small-firm years too; IVS is unchanged."""
    rates = _resolve_apprentice(_raw(_INDUSTRIA_SHARES), headcount)
    assert rates.employer_rate_months_0_11 == Decimal(first)
    assert rates.employer_rate_months_12_23 == Decimal(second)
    assert rates.employer_rate_after == Decimal(after)
    assert rates.employee_rate == Decimal(employee)
    assert rates.employee_ivs_rate == Decimal("0.0584")
    assert rates.employer_ivs_rate_after == Decimal("0.1000")


def test_shares_without_an_open_tier_raise() -> None:
    """A share list must close with an open tier, like the INPS tiers."""
    with pytest.raises(DataIntegrityError, match="exactly one open tier"):
        _resolve_apprentice(_raw(_INDUSTRIA_SHARES[:2]), 10)


def test_large_firm_apprentice_rates_keep_ivs_and_source() -> None:
    """Check every large-firm apprentice rate and its source.

    INPS circ. 76/2022: on EUR 1,000 at 20 staff, 11.61% + 2.30%
    is EUR 139.10 in each employer period; 5.84% + 0.30% is EUR 61.40
    for the worker. The 10% IVS share remains EUR 100, never EUR 15.
    """
    source = RuleProvenance.model_validate({"status": "missing"})
    raw = _raw(_INDUSTRIA_SHARES).model_copy(update={"provenance": source})
    assert _resolve_apprentice(raw, 20) == ApprenticeRates(
        employee_rate=Decimal("0.0614"),
        employee_ivs_rate=Decimal("0.0584"),
        employer_rate_months_0_11=Decimal("0.1391"),
        employer_ivs_rate_months_0_11=Decimal("0.1000"),
        employer_rate_months_12_23=Decimal("0.1391"),
        employer_ivs_rate_months_12_23=Decimal("0.1000"),
        employer_rate_after=Decimal("0.1391"),
        employer_ivs_rate_after=Decimal("0.1000"),
        provenance=source,
    )


def test_unsorted_tiers_choose_the_narrowest_including_zero() -> None:
    """Choose the narrowest tier irrespective of input order.

    At zero employees, a EUR 1,000 base at 10% costs EUR 100,
    not EUR 200 at 20%; the open 30% tier only starts above one.
    The bounded tier order in the data must not change the rate.
    """
    raw = InpsRawRates.model_validate({
        "employer_tiers": [
            {"max_employees": 1, "rate": "0.20", "ivs_rate": "0.10"},
            {"max_employees": 0, "rate": "0.10", "ivs_rate": "0.05"},
            {"max_employees": None, "rate": "0.30", "ivs_rate": "0.15"},
        ],
        "employee_tiers": [
            {"max_employees": 1, "rate": "0.08", "ivs_rate": "0.07"},
            {"max_employees": 0, "rate": "0.04", "ivs_rate": "0.03"},
            {"max_employees": None, "rate": "0.09", "ivs_rate": "0.08"},
        ],
        "ceiling": None,
    })
    for headcount, employer, employer_ivs, employee, employee_ivs in (
        (0, "0.10", "0.05", "0.04", "0.03"),
        (1, "0.20", "0.10", "0.08", "0.07"),
        (2, "0.30", "0.15", "0.09", "0.08"),
    ):
        assert _resolve_inps(raw, headcount) == InpsRates(
            employer_rate=Decimal(employer),
            employer_ivs_rate=Decimal(employer_ivs),
            employee_rate=Decimal(employee),
            employee_ivs_rate=Decimal(employee_ivs),
            wage_integration_employer_rate=Decimal(0),
            wage_integration_employee_rate=Decimal(0),
            ceiling=None,
        )


@pytest.mark.parametrize("side", ["employer", "employee", "apprentice share"])
def test_duplicate_bounded_tier_after_open_tier_is_rejected(side: str) -> None:
    """Reject contradictory rate tables even when the open tier comes first.

    At 10 staff, two conflicting EUR 100 and EUR 200 shares on a
    EUR 1,000 base cannot both be the same bounded headcount tier.
    Even an open tier listed first must not hide that conflict.
    """
    shares: list[dict[str, Any]] = [
        {"max_employees": None, "employer_rate": "0.03", "employee_rate": "0"},
        {"max_employees": 10, "employer_rate": "0.10", "employee_rate": "0"},
        {"max_employees": 10, "employer_rate": "0.20", "employee_rate": "0"},
    ]
    if side == "apprentice share":
        with pytest.raises(DataIntegrityError, match="duplicate max_employees"):
            _resolve_apprentice(_raw(shares), 10)
        return
    tiers = [
        {
            "max_employees": s["max_employees"],
            "rate": s["employer_rate"],
            "ivs_rate": "0",
        }
        for s in shares
    ]
    valid = [{"max_employees": None, "rate": "0.10", "ivs_rate": "0"}]
    raw = InpsRawRates.model_validate({
        "employer_tiers": tiers if side == "employer" else valid,
        "employee_tiers": tiers if side == "employee" else valid,
        "ceiling": None,
    })
    with pytest.raises(DataIntegrityError, match=f"{side}-rate tiers: duplicate"):
        _resolve_inps(raw, 10)


@pytest.mark.parametrize("side", ["employer", "employee", "apprentice share"])
def test_missing_open_tier_identifies_the_bad_rate_table(side: str) -> None:
    """Identify the table missing its unbounded tier.

    At 20 staff an unbounded INPS tier is required: otherwise the
    EUR 1,000 base would incorrectly retain the 10-staff EUR 100 rate.
    """
    if side == "apprentice share":
        with pytest.raises(DataIntegrityError, match="apprentice share-rate tiers:"):
            _resolve_apprentice(_raw(_INDUSTRIA_SHARES[:2]), 20)
        return
    bounded = [{"max_employees": 10, "rate": "0.10", "ivs_rate": "0"}]
    open_tier = [{"max_employees": None, "rate": "0.20", "ivs_rate": "0"}]
    raw = InpsRawRates.model_validate({
        "employer_tiers": bounded if side == "employer" else open_tier,
        "employee_tiers": bounded if side == "employee" else open_tier,
        "ceiling": None,
    })
    with pytest.raises(DataIntegrityError, match=f"{side}-rate tiers:"):
        _resolve_inps(raw, 20)
