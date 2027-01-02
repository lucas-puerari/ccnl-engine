"""A fund an event names is not paid by the run too, and the unnamed event notice.

``BilateralFundEvent.fund`` names the fund of the amounts: the run leaves out
that fund and the others of its group.  An event out of the Cassa Edile share
that names no fund, while the run withholds a default quota, cannot be told
apart from it: the run stops and asks for the name.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.fund.health.event.rules import (
    UNNAMED_FUND,
    event_fund_notice,
    less_event_funds,
)
from italian_payroll_engine.fund.health.models import ContractualFund, FundAmount
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.models import (
    SourceDocument,
    SourceKind,
    SourceLocation,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.inputs import BilateralFundEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 3, 31)


def _fund(
    code: str,
    *,
    group: str | None = None,
    default_paid: bool = False,
    employee: Decimal | None = None,
) -> ContractualFund:
    """Build a fund of the CCNL, paid by the run when ``default_paid`` is set.

    Returns:
        A fund with an optional fixed monthly worker share.
    """

    def monthly(value: Decimal) -> FundAmount:
        return FundAmount(
            monthly=TimeSeries(
                periods=(
                    ValidityPeriod(valid_from=_DAY, valid_until=None, value=value),
                ),
            ),
        )

    return ContractualFund(
        code=code,
        description="Test fund",
        group=group,
        default_paid=default_paid,
        employer=monthly(Decimal(10)),
        employee=None if employee is None else monthly(employee),
        provenance=RuleProvenance(
            status=ProvenanceStatus.DERIVED,
            location=SourceLocation(
                source_document=SourceDocument(
                    document_id="fund-clause",
                    title="Fund clause",
                    kind=SourceKind.ASSOCIAZIONE,
                ),
            ),
        ),
    )


def _event(fund: str | None, *, in_cassa_share: bool = True) -> BilateralFundEvent:
    """Build a EUR 10 event of March 2026, the fund given or not stated.

    Returns:
        The event, with its Cassa Edile share flag as given.
    """
    return BilateralFundEvent(
        event_date=_DAY,
        employee_amount=Decimal(10),
        employer_amount=Decimal(10),
        in_cassa_edile_share=in_cassa_share,
        fund=fund,
    )


def _ctx(*events: BilateralFundEvent) -> RunContext:
    """Build a run context with the given events and no contractual fund option.

    Returns:
        The run context the event rules read.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 3),
        run=PayrollRun.regular(2026, 3),
        payment_date=_DAY,
        ccnl_id="turismo-federalberghi",
        level_code="4",
        events=events,
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_a_named_fund_and_its_group_are_left_to_the_event() -> None:
    """Event names fund_a, group g1 also holds fund_b: both leave, the rest stays."""
    funds = (
        _fund("fund_a", group="g1", employee=Decimal(1)),
        _fund("fund_b", group="g1"),
        _fund("fund_c", employee=Decimal(2)),
        _fund("fund_d", group="g2"),
        _fund("fund_e", default_paid=True),
    )
    left = less_event_funds(_ctx(_event("fund_a")), funds)
    assert [f.code for f in left] == ["fund_c", "fund_d", "fund_e"]


@pytest.mark.parametrize("codes", [("fund_a",), ("fund_a", "fund_b")])
def test_an_unnamed_event_beside_default_quotas_asks_for_the_name(
    codes: tuple[str, ...],
) -> None:
    """An unnamed out-of-share event must identify which default quota it replaces."""
    funds = tuple(_fund(c, default_paid=True, employee=Decimal(1)) for c in codes)
    with pytest.raises(MissingRequiredFactError, match=", ".join(codes)) as error:
        less_event_funds(_ctx(_event(None, in_cassa_share=False)), funds)
    assert error.value.feature == "bilateral_fund"


def test_an_unnamed_event_inside_the_cassa_share_raises_nothing() -> None:
    """Unnamed event inside the Cassa Edile share: no quota question, fund kept."""
    funds = (_fund("fund_a", default_paid=True, employee=Decimal(1)),)
    left = less_event_funds(_ctx(_event(None)), funds)
    assert [f.code for f in left] == ["fund_a"]


def test_only_a_default_paid_fund_with_a_worker_share_is_a_quota() -> None:
    """Fund_c is not paid by default, fund_d has no worker share: no quota, no raise."""
    funds = (
        _fund("fund_c", employee=Decimal(2)),
        _fund("fund_d", default_paid=True),
    )
    left = less_event_funds(_ctx(_event(None, in_cassa_share=False)), funds)
    assert [f.code for f in left] == ["fund_c", "fund_d"]


def test_an_unnamed_event_with_no_fund_paid_alone_is_allowed() -> None:
    """An unnamed event and no default quota to repeat: nothing is raised."""
    left = less_event_funds(_ctx(_event(None, in_cassa_share=False)), ())
    assert left == ()


def test_the_notice_names_the_funds_paid_and_blocks_nothing() -> None:
    """Unnamed event beside fund_a paid: one provisional notice, not blocking."""
    paid = (_fund("fund_a", default_paid=True),)
    (issue,) = event_fund_notice(_ctx(_event(None)), paid)
    assert issue.code == UNNAMED_FUND
    assert issue.status == CalculationStatus.PROVISIONAL
    assert issue.capability == "contractual_funds"
    assert issue.blocks is False
    assert "fund_a" in issue.message


def test_no_notice_when_every_event_names_its_fund() -> None:
    """Every event names its fund: no notice, even with funds paid."""
    paid = (_fund("fund_a", default_paid=True),)
    assert event_fund_notice(_ctx(_event("fund_a")), paid) == ()


def test_no_notice_without_a_fund_paid_by_the_run() -> None:
    """An unnamed event and no fund paid by the run: nothing to repeat, no notice."""
    assert event_fund_notice(_ctx(_event(None)), ()) == ()
