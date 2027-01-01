"""The separate tax an employer withholds on an advance on the TFR.

Metalmeccanico C3 hired on 1 January 2022, January 2026: 49 months of service and
a fund of 10,000 of which 1,000 are revaluations already taxed.  The expected tax
comes from the formula of art. 19 cc. 1 and 4 TUIR on the TFR the run accrues.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import TfrAdvancePaid, TfrFundBalance
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.severance.advance.posting.services import (
    tax_issues,
)
from italian_payroll_engine.severance.advance.services import pay_tfr
from italian_payroll_engine.severance.advance.tax.rules import (
    AccruedTfr,
    AdvanceTax,
    _gap,
    advance_tax,
)
from italian_payroll_engine.severance.loaders import load_tfr_settlement_rules
from italian_payroll_engine.severance.settlement.fund.services import _Fund
from tests.integration.italian_payroll_engine.severance.advance.test_services import (
    _event,
    _request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_FUND = TfrFundBalance(2025, Decimal(10000), Decimal(1000), Decimal(0))
_HIRED = EmploymentPeriod(date(2022, 1, 1))
_AGENT: dict[str, Any] = {
    "ccnl_id": "metalmeccanico-federmeccanica",
    "level_code": "C3",
    "contributable_hours": None,
    "weekly_hours": None,
    "tfr_fund": _FUND,
    "employment_period": _HIRED,
}


def _cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _context(month: int = 1, **changes: Any) -> RunContext:  # noqa: ANN401
    request = _request(month, _event(month, "700"), **{**_AGENT, **changes})
    return build_context(request, bundled_repository(), bundled_policies())


def _tax(
    ctx: RunContext,
    fund: _Fund,
    amount: str = "700",
    *,
    of_quota: bool = False,
    started: date = _HIRED.started_on,
    advances: tuple[TfrAdvancePaid, ...] = (),
) -> AdvanceTax:
    accrued = AccruedTfr(started, fund, Decimal(100), advances)
    return advance_tax(ctx, accrued, Decimal(amount), of_quota=of_quota)


def test_the_advances_of_the_years_before_raise_the_rate_and_their_tax_counts() -> None:
    """20,000 of fund and 10,000 taxable paid before: the rate is on 28,100.

    Reference income is 28,100 x 144 / 49, about 82,580. The 2006 scale
    gives 27,596.04 vs 27,709.22. The tax of the 10,700 paid, less the
    2,300 already withheld, falls from 1,290.34 to 1,275.67.
    """
    fund = _Fund(
        Decimal(20000), Decimal(2000), Decimal(10000), Decimal(10000), Decimal(2300)
    )
    tax = _tax(_context(), fund, of_quota=True)
    reference = Decimal(28100) * 144 / 49
    irpef = Decimal(5980 + 2475) + (reference - 33500) * Decimal("0.39")

    assert tax.inputs["brackets_year"] == "2006"
    assert tax.inputs["tfr_taxable"] == Decimal(28100)
    assert tax.inputs["advances_taxable"] == Decimal(10700)
    assert tax.inputs["advances_tax"] == Decimal(2300)
    assert tax.tax == _cents(Decimal(10700) * irpef / reference) - 2300
    assert tax.tax == Decimal("1275.67")
    assert tax.taxable == Decimal(700)


def test_a_fund_advance_excludes_its_proportional_revaluation() -> None:
    """The advance takes 200/1,000 of the already taxed EUR 100 revaluation."""
    fund = _Fund(Decimal(900), Decimal(100), Decimal(0))
    # The current EUR 100 quota brings the fund to EUR 1,000. Exclude EUR 20
    # from the advance. On the full EUR 900 taxable fund, 900 x 144 / 49 is
    # in the 23% first band; that same rate on EUR 180 withholds EUR 41.40.
    reference = _cents(Decimal(900) * 144 / 49)
    tax = _tax(_context(), fund, "200")

    assert tax.taxable == Decimal(180)
    assert tax.tax == Decimal("41.40")
    assert tax.inputs["taxable"] == Decimal(180)
    assert tax.inputs["reference_income"] == reference
    assert tax.inputs["average_rate"] == Decimal("0.23")


def test_more_withheld_before_than_due_leaves_no_tax() -> None:
    """No refund on an advance: the conguaglio is at the end."""
    fund = _Fund(Decimal(9000), Decimal(0), Decimal(1000), Decimal(1000), Decimal(5000))
    tax = _tax(_context(), fund)

    assert (tax.tax, tax.gap) == (Decimal(0), None)


@pytest.mark.parametrize(
    ("started", "ended", "period_known", "months"),
    [
        (date(2025, 12, 1), None, True, "2"),
        (date(2026, 1, 17), None, True, "1"),
        (date(2026, 1, 20), None, True, "1"),
        (date(2025, 12, 1), date(2026, 1, 10), True, "1"),
        (date(2025, 12, 1), date(2026, 2, 28), True, "2"),
        (date(2025, 12, 1), None, False, "2"),
    ],
    ids=[
        "two",
        "fifteen-days",
        "under-fifteen",
        "ended-before",
        "ends-later",
        "no-period",
    ],
)
def test_the_months_of_service_up_to_the_run(
    started: date, ended: date | None, period_known: bool, months: str
) -> None:
    """To the last day of January, or to the end before it, and at least one."""
    ctx = _context()
    period = EmploymentPeriod(started, ended) if period_known else None
    ctx = replace(
        ctx, request=replace(ctx.request, employment_period=period, events=())
    )
    empty = _Fund(Decimal(0), Decimal(0), Decimal(0))

    tax = _tax(ctx, empty, "100", started=started)

    assert tax.inputs["months_of_service"] == months
    assert tax.inputs["tfr_taxable"] == Decimal(100)
    assert tax.tax == Decimal(23)


def test_a_year_without_rules_withholds_nothing() -> None:
    """From 2027 the TUIR is another law: the advance is paid without its tax."""
    ctx = _context()
    rules = ctx.contract.year_rules.model_copy(update={"tfr_settlement": None})
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=rules))
    effect = pay_tfr(ctx, Decimal(100), run_to_pension_fund=False)

    assert [d.reason_code for d in effect.decisions] == [
        "tfr_advance_paid",
        "rule_not_in_bundle",
    ]
    assert effect.decisions[1].rule_version == str(rules.year)
    assert effect.decisions[1].source is None
    (issue,) = effect.issues
    assert "no tax is withheld on it" in issue.message
    assert issue.blocks


def test_a_tax_computed_has_no_issue() -> None:
    """Only a gap raises one."""
    assert tax_issues(AdvanceTax(Decimal(1), Decimal(0))) == ()


@pytest.mark.parametrize(
    ("fund", "advances", "reason", "fact"),
    [
        (
            _Fund(Decimal(1000), None, Decimal(0)),
            (),
            "required_fact_missing",
            "revaluations",
        ),
        (
            _Fund(Decimal(1000), Decimal(0), Decimal(0)),
            (TfrAdvancePaid(date(2026, 1, 5), Decimal(40)),),
            "advances_of_year_untaxed",
            "advances",
        ),
    ],
    ids=["revaluations", "advance_of_the_year_without_tax"],
)
def test_a_fact_of_the_fund_or_of_an_advance_stops_the_tax(
    fund: _Fund,
    advances: tuple[TfrAdvancePaid, ...],
    reason: str,
    fact: str,
) -> None:
    """The taxable of the advance cannot be told."""
    rules = load_tfr_settlement_rules(2026)
    accrued = AccruedTfr(date(2022, 1, 1), fund, Decimal(100), advances)

    ctx = _context()
    gap = _gap(ctx, accrued, rules)

    assert gap is not None
    assert (gap.reason, gap.fact) == (reason, fact)
    assert advance_tax(ctx, accrued, Decimal(100), of_quota=False) == AdvanceTax(
        gap=gap
    )
