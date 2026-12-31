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

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import TfrAdvancePaid, TfrFundBalance, TfrQuotaYtd
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import SEVERANCE_WITHHOLDING
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.severance.advance.posting.services import (
    ADVANCE_TAXED,
    tax_issues,
)
from italian_payroll_engine.severance.advance.services import pay_tfr
from italian_payroll_engine.severance.advance.tax.rules import (
    AccruedTfr,
    AdvanceTax,
    advance_tax,
)
from italian_payroll_engine.severance.settlement.fund.services import _Fund
from tests.mutation.italian_payroll_engine.severance.advance.test_services import (
    _closed,
    _event,
    _request,
    _run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.results import PeriodResult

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


def _irpef(income: Decimal) -> Decimal:
    first = min(income, Decimal(28000)) * Decimal("0.23")
    second = max(min(income, Decimal(50000)) - Decimal(28000), Decimal(0))
    return first + second * Decimal("0.33")


def _taxed(result: PeriodResult) -> list[CalculationDecision]:
    return [d for d in result.decisions if d.reason_code == ADVANCE_TAXED]


def _tax_entries(result: PeriodResult) -> list[Decimal]:
    return [
        e.amount for e in result.ledger_entries if e.account is AccountKind.SEPARATE_TAX
    ]


def _context(month: int = 1, **changes: Any) -> RunContext:  # noqa: ANN401
    request = _request(month, _event(month, "700"), **{**_AGENT, **changes})
    return build_context(request, bundled_repository(), bundled_policies())


def test_the_average_rate_taxes_the_advance_net_of_its_revaluations() -> None:
    """A tenth of the fund is taxed already: so is a share of the advance."""
    result = _run(1, _event(1, "700"), **_AGENT)
    (decision,) = _taxed(result)
    (paid,) = (d for d in result.decisions if "advance" in d.inputs)
    gross = paid.inputs["accrued"]
    assert isinstance(gross, Decimal)
    taxable = 700 - _cents(700 * 1000 / gross)
    whole = gross - 1000
    reference = whole * 144 / 49
    rate = _irpef(reference) / reference
    tax = _cents(taxable * rate)

    assert (decision.status, decision.amount) == (CalculationStatus.FINAL, tax)
    assert decision.capability == "termination_tfr"
    assert decision.rule == "tax/2026/tfr-settlement:reference_income"
    assert decision.rule_version != "2026"
    assert decision.source is not None
    shown = {k: v for k, v in decision.inputs.items() if k != "average_rate"}
    assert shown == {
        "taxable": taxable,
        "tfr_taxable": whole,
        "months_of_service": "49",
        "reference_income": _cents(reference),
        "brackets_year": "2026",
        "advances_taxable": taxable,
        "advances_tax": Decimal(0),
    }
    assert abs(Decimal(decision.inputs["average_rate"]) - rate) < Decimal("1e-20")
    (entry,) = (
        e for e in result.ledger_entries if e.account is AccountKind.SEPARATE_TAX
    )
    assert (entry.amount, entry.remittance_code) == (tax, SEVERANCE_WITHHOLDING)
    assert entry.pay_item_kind == "tfr_advance_item"
    assert entry.entry_id == f"sep_tax_{entry.pay_item_id}"
    assert result.closing_state.accrual.tfr_quotas[0].advances == (
        TfrAdvancePaid(date(2026, 1, 20), Decimal(700), taxable, tax),
    )


def test_a_second_advance_is_taxed_with_the_first() -> None:
    """The rate on both, less what the first bore: the cents add up."""
    result = _run(1, _event(1, "700"), _event(1, "333.33"), **_AGENT)
    first, second = _taxed(result)
    parts = [Decimal(d.inputs["taxable"]) for d in (first, second)]
    both = sum(parts, Decimal(0))
    rate = second.inputs["average_rate"]
    assert isinstance(rate, Decimal)
    assert first.amount is not None
    assert second.amount == _cents(both * rate) - first.amount
    assert second.inputs["advances_taxable"] == both
    assert second.inputs["advances_tax"] == first.amount
    assert _tax_entries(result) == [first.amount, second.amount]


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
    assert tax.tax == _cents(Decimal(10700) * irpef / reference) - 2300
    assert tax.tax == Decimal("1275.67")
    assert tax.taxable == Decimal(700)


def test_more_withheld_before_than_due_leaves_no_tax() -> None:
    """No refund on an advance: the conguaglio is at the end."""
    fund = _Fund(Decimal(9000), Decimal(0), Decimal(1000), Decimal(1000), Decimal(5000))
    tax = _tax(_context(), fund)

    assert (tax.tax, tax.gap) == (Decimal(0), None)


@pytest.mark.parametrize(
    ("started", "ended", "months"),
    [
        (date(2025, 12, 1), None, "2"),
        (date(2026, 1, 17), None, "1"),
        (date(2026, 1, 20), None, "1"),
        (date(2025, 12, 1), date(2026, 1, 10), "1"),
        (date(2025, 12, 1), date(2026, 2, 28), "2"),
    ],
    ids=["two", "fifteen-days", "under-fifteen", "ended-before", "ends-later"],
)
def test_the_months_of_service_up_to_the_run(
    started: date, ended: date | None, months: str
) -> None:
    """To the last day of January, or to the end before it, and at least one."""
    ctx = _context()
    period = EmploymentPeriod(started, ended)
    ctx = replace(
        ctx, request=replace(ctx.request, employment_period=period, events=())
    )
    empty = _Fund(Decimal(0), Decimal(0), Decimal(0))

    tax = _tax(ctx, empty, "100", started=started)

    assert tax.inputs["months_of_service"] == months
    assert tax.inputs["tfr_taxable"] == Decimal(100)
    assert tax.tax == Decimal(23)


@pytest.mark.parametrize(
    ("changes", "code", "fact"),
    [
        (
            {"tfr_fund": replace(_FUND, revaluations=None)},
            "required_fact_missing",
            "revaluations",
        ),
        (
            {"tfr_fund": replace(_FUND, advances=None)},
            "required_fact_missing",
            "advances",
        ),
        (
            {"tfr_fund": replace(_FUND, advances=Decimal(10))},
            "required_fact_missing",
            "advances_taxable",
        ),
        (
            {"employment_period": EmploymentPeriod(date(2000, 12, 1))},
            "tfr_before_2001_not_modelled",
            None,
        ),
        (
            {
                "opening_state": _closed(
                    TfrQuotaYtd(
                        2026,
                        Decimal(100),
                        (TfrAdvancePaid(date(2026, 1, 2), Decimal(1)),),
                    ),
                    range(0),
                )
            },
            "advances_of_year_untaxed",
            "advances",
        ),
    ],
    ids=["revaluations", "advances", "their-tax", "before-2001", "of-the-year"],
)
def test_an_advance_whose_tax_is_not_known_is_paid_and_blocks(
    changes: dict[str, Any], code: str, fact: str | None
) -> None:
    """The advance is paid, no tax is withheld and the run is not payable."""
    result = _run(1, _event(1, "700"), **{**_AGENT, **changes})
    (issue,) = (i for i in result.issues if i.code.startswith("tfr_advance_tax"))
    (decision,) = (
        d
        for d in result.decisions
        if d.reason_code == code and "advance" not in d.inputs
    )

    assert issue.code == f"tfr_advance_tax_{code}"
    assert issue.message.startswith("the advance is paid without its tax: ")
    assert (issue.fact, issue.capability) == (fact, "termination_tfr")
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.blocks
    assert (decision.status, decision.amount) == (CalculationStatus.INCOMPLETE, None)
    assert _tax_entries(result) == []
    kept = result.closing_state.accrual.tfr_quotas[-1].advances[-1]
    assert (kept.amount, kept.taxable, kept.tax) == (Decimal(700), None, None)


def test_an_advance_not_checked_has_one_issue() -> None:
    """Without the fund neither the TFR nor the tax is known: one missing fact."""
    result = _run(1, _event(1, "700"), **{**_AGENT, "tfr_fund": None})
    codes = [i.code for i in result.issues if i.code.startswith("tfr_advance")]

    assert codes == ["tfr_advance_required_fact_missing"]
    assert _tax_entries(result) == []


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


def test_a_tax_computed_has_no_issue() -> None:
    """Only a gap raises one."""
    assert tax_issues(AdvanceTax(Decimal(1), Decimal(0))) == ()
