"""Yearly fund amounts charged in equal instalments in named months.

FIA, impiegati agricoli art. 42: two equal instalments by 10 January and
30 June, so 520 a year is 260 in January and in June and nothing else.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.fund.health.yearly.rules import (
    partial_year_paths,
    yearly_share,
)


def _fia() -> ContractualFund:
    (fund,) = [
        f
        for f in load_ccnl("impiegati-tecnici-agricoli").parameters.health_funds
        if f.code == "fia_sanitario"
    ]
    return fund


def test_two_instalments_split_the_year_in_half() -> None:
    """January and June are charged, half of the year each."""
    fund = _fia()
    assert fund.yearly_parts == Decimal(2)
    assert [m for m in range(1, 13) if fund.charged_on(date(2026, m, 1))] == [1, 6]


def test_a_monthly_fund_is_charged_every_month() -> None:
    """Without months the fund is charged a twelfth every month."""
    fund = _fia().model_copy(update={"charged_in_months": frozenset()})
    assert fund.yearly_parts == Decimal(12)
    assert fund.charged_on(date(2026, 3, 1)) is None


@pytest.mark.parametrize(
    ("update", "message"),
    [
        ({"charged_in_months": frozenset({13})}, "months 1-12"),
        (
            {
                "charged_in_month": {
                    "periods": [
                        {"valid_from": "2024-01-01", "valid_until": None, "value": "1"}
                    ]
                }
            },
            "charged_in_month or",
        ),
    ],
)
def test_wrong_instalment_months_are_refused(
    update: dict[str, object], message: str
) -> None:
    """A month out of the year, or both ways of charging, is refused."""
    data = _fia().model_dump() | update
    with pytest.raises(ValueError, match=message):
        ContractualFund.model_validate(data)


def test_enrolment_twelfths_need_instalment_months() -> None:
    """The regulation of the FIA reads instalments; a monthly fund has none."""
    data: dict[str, object] = _fia().model_dump() | {"charged_in_months": frozenset()}
    with pytest.raises(ValueError, match="enrolment_twelfths needs"):
        ContractualFund.model_validate(data)


def test_the_whole_first_year_is_of_a_fund_charged_monthly() -> None:
    """A fund charged in named months settles the hiring in its own way."""
    data = _fia().model_dump() | {"first_year_whole_from": date(2025, 1, 1)}
    with pytest.raises(ValueError, match="fia_sanitario: first_year_whole_from is of"):
        ContractualFund.model_validate(data)


def test_an_element_of_the_pay_needs_the_element() -> None:
    """Without an ``alternative`` there is nothing to put in the pay."""
    data = _fia().model_dump() | {"alternative_in_pay": True}
    assert data["alternative"] is None
    with pytest.raises(ValueError, match="fia_sanitario: alternative_in_pay needs an"):
        ContractualFund.model_validate(data)


@pytest.mark.parametrize(
    ("twelfths", "period", "path"),
    [
        (False, EmploymentPeriod(date(2026, 3, 2)), True),
        (False, EmploymentPeriod(date(2025, 3, 1)), False),
        (False, EmploymentPeriod(date(2026, 1, 1)), False),
        (False, EmploymentPeriod(date(2026, 1, 2)), True),
        (True, EmploymentPeriod(date(2026, 3, 2)), False),
        (True, EmploymentPeriod(date(2025, 3, 1), date(2026, 5, 31)), True),
    ],
    ids=[
        "no_rule_hired",
        "no_rule_whole_year",
        "no_rule_hired_new_year",
        "no_rule_hired_the_day_after",
        "rule_hired",
        "rule_leaves",
    ],
)
def test_the_partial_year_path(
    twelfths: bool,
    period: EmploymentPeriod,
    path: bool,
) -> None:
    """Without the rule a hiring in the year is open; with it only an end."""
    ccnl = load_ccnl("impiegati-tecnici-agricoli")
    funds = tuple(
        f.model_copy(update={"enrolment_twelfths": twelfths})
        for f in ccnl.parameters.health_funds
    )
    params = ccnl.parameters.model_copy(update={"health_funds": funds})
    ctx = SimpleNamespace(
        request=SimpleNamespace(employment_period=period),
        contract=SimpleNamespace(
            ccnl=ccnl.model_copy(update={"parameters": params}),
            tctx=SimpleNamespace(competence=date(2026, 5, 1)),
        ),
    )
    assert bool(partial_year_paths(ctx)) is path  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("hired", "january"),
    [(date(2026, 1, 10), "260.00"), (date(2026, 1, 11), "476.67")],
)
def test_the_hiring_after_10_january_owes_twelfths(hired: date, january: str) -> None:
    """Of 520 a year: half by 10 January, eleven twelfths from the day after."""
    ctx = SimpleNamespace(
        request=SimpleNamespace(employment_period=EmploymentPeriod(hired)),
        contract=SimpleNamespace(tctx=SimpleNamespace(competence=date(2026, 1, 1))),
    )
    share = yearly_share(_fia(), ctx)  # type: ignore[arg-type]
    assert share is not None
    assert round(520 * share, 2) == Decimal(january)
