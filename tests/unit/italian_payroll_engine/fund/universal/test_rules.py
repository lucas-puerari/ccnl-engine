"""The rate a fund is owed for every worker, enrolled or not.

A fund at 1% on the contractual minimum: 1000.00 of minimo and 499.50 of
contingenza make 14.995, rounded to 15.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.fund.contractual.rules import (
    ContractualRun,
    contractual_rules,
    contractual_run,
)
from italian_payroll_engine.fund.models import EmployerFund, FundContributionBase
from italian_payroll_engine.fund.universal.rules import (
    contractual_clause,
    universal_amount,
    universal_fund,
    universal_rules,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_FUND_SOURCE = RuleProvenance.model_validate({"status": "missing"})
_RATE_SOURCE = RuleProvenance.model_validate({
    "status": "missing",
    "note": "the source of the rate",
})
_START = date(2023, 2, 28)


def _series(value: str, provenance: RuleProvenance | None = None) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=_START,
        valid_until=None,
        value=Decimal(value),
        provenance=provenance,
    )
    return TimeSeries(periods=(period,))


def _fund(
    code: str = "PRIAMO",
    *,
    universal: TimeSeries | None = None,
    extra_months: bool = True,
) -> EmployerFund:
    return EmployerFund(
        code=code,
        description=code,
        rate=_series("0.015"),
        contribution_base=FundContributionBase.CONTRACTUAL_MINIMUM,
        minimum_allowances=("CONTINGENZA",),
        universal_rate=universal,
        extra_months=extra_months,
        provenance=_FUND_SOURCE,
    )


def _ctx(
    *funds: EmployerFund,
    kind: RunKind = RunKind.REGULAR,
    posts_pay: bool = True,
    day: date = date(2026, 6, 1),
) -> RunContext:
    allowances = (
        (SimpleNamespace(code="CONTINGENZA", individual=False), Decimal("499.50")),
        (SimpleNamespace(code="EDR", individual=False), Decimal("10.33")),
    )
    parameters = SimpleNamespace(
        employer_funds=funds, contractual_fund_contribution=None
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(parameters=parameters),
                tctx=SimpleNamespace(competence=day),
            ),
            chain=SimpleNamespace(
                base=Decimal(1000), seniority=Decimal(50), allowances=allowances
            ),
            run_kind=kind,
            proration=SimpleNamespace(posts_pay=posts_pay),
        ),
    )


def test_the_fund_is_the_first_with_a_rate_for_everyone() -> None:
    """A fund without the rate is passed over; no such fund, none."""
    owed = _fund("B", universal=_series("0.01"))
    assert universal_fund(_ctx(_fund("A"), owed).contract.ccnl) is owed
    assert universal_fund(_ctx(_fund("A")).contract.ccnl) is None


def test_the_rate_is_on_the_base_of_the_fund() -> None:
    """The EDR and the scatti, not named by the fund, stay out."""
    fund = _fund(universal=_series("0.01"))
    assert universal_amount(_ctx(fund), fund) == Decimal("15.00")


def test_no_amount_without_a_rate_in_force() -> None:
    """Before the first period, on a gap, and for a fund without the rate."""
    fund = _fund(universal=_series("0.01"))
    gap = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=_START,
                valid_until=None,
                gap_kind=SalaryGapKind.NOT_APPLICABLE,
            ),
        )
    )
    assert universal_amount(_ctx(fund, day=date(2020, 1, 1)), fund) is None
    assert universal_amount(_ctx(fund), _fund(universal=gap)) is None
    assert universal_amount(_ctx(fund), _fund()) is None


@pytest.mark.parametrize(
    ("extra_months", "kind", "posts_pay", "owed"),
    [
        (False, RunKind.REGULAR, True, True),
        (False, RunKind.REGULAR, False, False),
        (False, RunKind.FOURTEENTH, True, False),
        (True, RunKind.FOURTEENTH, True, True),
    ],
    ids=["month", "no-pay", "fourteenth-out", "fourteenth-in"],
)
def test_the_runs_that_owe_it(
    extra_months: bool, kind: RunKind, posts_pay: bool, owed: bool
) -> None:
    """The runs that pay the month, the extra ones when the fund counts them."""
    series = _series("0.01")
    fund = _fund(universal=series, extra_months=extra_months)
    due = ContractualRun(Decimal("15.00"), series)
    result = contractual_run(_ctx(fund, kind=kind, posts_pay=posts_pay))
    assert result == (due if owed else ContractualRun())


def test_no_fund_and_no_rate_in_force_owe_nothing() -> None:
    """Nothing is owed and no clause is read."""
    before = _ctx(_fund(universal=_series("0.01")), day=date(2020, 1, 1))
    for ctx in (_ctx(_fund()), before):
        assert contractual_run(ctx) == ContractualRun()
        assert contractual_rules(ctx, "ccnl/x") == ()
        assert universal_rules(ctx, "ccnl/x") == ()


def test_the_clause_read_by_the_run() -> None:
    """The period of the rate, on its own source or the one of the fund."""
    rule = "ccnl/x:employer_funds[PRIAMO].universal_rate[2023-02-28]"
    fund = _ctx(_fund(universal=_series("0.01")))
    rate = _ctx(_fund(universal=_series("0.01", _RATE_SOURCE)))
    assert contractual_rules(fund, "ccnl/x") == ((rule, _FUND_SOURCE),)
    assert contractual_rules(rate, "ccnl/x") == ((rule, _RATE_SOURCE),)


def test_the_clause_of_the_decision() -> None:
    """The fund with the rate, else the monthly amount and its source."""
    spec = SimpleNamespace(provenance=_RATE_SOURCE)

    def ccnl(fund: EmployerFund, amount: object) -> CCNL:
        parameters = SimpleNamespace(
            employer_funds=(fund,), contractual_fund_contribution=amount
        )
        return cast("CCNL", SimpleNamespace(parameters=parameters))

    owed = _fund(universal=_series("0.01"))
    assert contractual_clause(ccnl(owed, None)) == (
        "employer_funds[PRIAMO].universal_rate",
        _FUND_SOURCE,
    )
    assert contractual_clause(ccnl(_fund(), spec)) == (
        "contractual_fund_contribution",
        _RATE_SOURCE,
    )
    assert contractual_clause(ccnl(_fund(), None)) == (
        "contractual_fund_contribution",
        None,
    )
