"""Direct checks of the missing facts behind an equalisation payment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.equalisation.models import EqualisationElement
from italian_payroll_engine.compensation.equalisation.validators import (
    equalisation_issues,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import RunKind
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

_SERVICE = (
    "equalisation_service_unknown",
    None,
    CalculationStatus.INCOMPLETE,
    IssueCause.CONDITION,
    True,
)
_PAY = (
    "pay_above_ccnl_unknown",
    "pay_above_ccnl",
    CalculationStatus.INCOMPLETE,
    IssueCause.FACT,
    True,
)
_UNPAID = (
    "unpaid_absence_days_unknown",
    "unpaid_absence_days",
    CalculationStatus.INCOMPLETE,
    IssueCause.FACT,
    True,
)
_OPTION = (
    "guarantee_element_settlement_unstated",
    "options",
    CalculationStatus.PROVISIONAL,
    IssueCause.FACT,
    False,
)
_OLD = date(2025, 1, 1)
_OFFSET_NOTICE = CalculationIssue(
    code="equalisation_qualifying_pay_unstated",
    capability="base_salary",
    message=(
        "The guarantee is paid without an offset. State the amount under the "
        "implementing company agreement in "
        "PeriodFacts.qualifying_second_level_paid; state zero if none applies."
    ),
    fact="qualifying_second_level_paid",
    status=CalculationStatus.PROVISIONAL,
    blocks=False,
)


@pytest.mark.parametrize(
    ("month", "started", "bargaining", "stated", "requires_facts", "kind", "expected"),
    [
        (11, _OLD, False, None, True, RunKind.REGULAR, (None, _PAY, _UNPAID, _OPTION)),
        (11, _OLD, False, "pay", True, RunKind.REGULAR, (None, None, _UNPAID, _OPTION)),
        (11, _OLD, False, "unpaid", True, RunKind.REGULAR, (None, _PAY, None, _OPTION)),
        (11, _OLD, False, "option", True, RunKind.REGULAR, (None, _PAY, _UNPAID, None)),
        (11, None, False, None, True, RunKind.REGULAR, (_SERVICE, None, None, None)),
        (10, None, False, None, True, RunKind.REGULAR, (None,) * 4),
        (11, _OLD, False, None, False, RunKind.REGULAR, (None,) * 4),
        (11, date(2026, 1, 1), False, None, True, RunKind.REGULAR, (None,) * 4),
        (11, None, None, None, True, RunKind.REGULAR, (None,) * 4),
        (11, None, True, None, True, RunKind.REGULAR, (None,) * 4),
        (11, _OLD, False, None, True, RunKind.THIRTEENTH, (None,) * 4),
    ],
)
def test_only_facts_material_to_the_due_element(
    month: int,
    started: date | None,
    *,
    bargaining: bool | None,
    stated: str | None,
    requires_facts: bool,
    kind: RunKind,
    expected: tuple[
        tuple[str, str | None, CalculationStatus, IssueCause, bool] | None, ...
    ],
) -> None:
    """Ask for service before the facts relevant only to a positive share."""
    ctx = build_context(_req(month), bundled_repository(), bundled_policies())
    element = EqualisationElement(
        code="yearly",
        yearly=Decimal(120),
        paid_in_month=11,
        deduct_individual=requires_facts,
        worked_days=requires_facts,
        employer_option=requires_facts,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING, note="test"),
    )
    ccnl = ctx.contract.ccnl
    params = ccnl.parameters.model_copy(update={"equalisation_element": element})
    request = replace(
        ctx.request,
        employer=replace(
            ctx.request.employer,
            second_level_premium=bargaining,
            options={"guarantee_element": "cash"} if stated == "option" else {},
        ),
        employment_period=None if started is None else EmploymentPeriod(started),
        prior_year=PriorYearTaxFacts(
            pay_above_ccnl=Decimal(0) if stated == "pay" else None,
            unpaid_absence_days=0 if stated == "unpaid" else None,
        ),
    )
    ctx = replace(
        ctx,
        request=request,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
        payment=replace(ctx.payment, run_id=replace(ctx.payment.run_id, kind=kind)),
    )
    issues = equalisation_issues(ctx)
    assert (
        tuple(
            None
            if issue is None
            else (issue.code, issue.fact, issue.status, issue.cause, issue.blocks)
            for issue in issues
        )
        == expected
    )
    assert all(issue is None or issue.capability == "base_salary" for issue in issues)


@pytest.mark.parametrize(
    ("bargaining", "difference", "expected"),
    [
        (True, True, ["equalisation_service_unknown"]),
        (True, False, []),
        (None, True, []),
    ],
)
def test_an_element_less_the_second_level_pay_asks_for_the_dates(
    *, bargaining: bool | None, difference: bool, expected: list[str]
) -> None:
    """A firm with second-level pay owes the difference: no date, no payment."""
    ctx = build_context(_req(11), bundled_repository(), bundled_policies())
    element = EqualisationElement(
        code="yearly",
        yearly=Decimal(120),
        paid_in_month=11,
        second_level_difference=difference,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING, note="test"),
    )
    ccnl = ctx.contract.ccnl
    params = ccnl.parameters.model_copy(update={"equalisation_element": element})
    ctx = replace(
        ctx,
        request=replace(
            ctx.request,
            employer=replace(ctx.request.employer, second_level_premium=bargaining),
            employment_period=None,
        ),
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
    )
    issues = [issue.code for issue in equalisation_issues(ctx) if issue is not None]
    assert issues == expected


@pytest.mark.parametrize(
    ("month", "premium", "paid", "notice"),
    [
        (6, None, None, True),
        (6, True, None, True),
        (6, False, None, True),
        (6, True, Decimal(0), False),
        (6, True, Decimal(110), False),
        (5, True, None, False),
        (7, True, None, False),
    ],
)
def test_unstated_qualifying_pay_is_only_a_notice_when_the_guarantee_is_due(
    month: int,
    premium: bool | None,
    paid: Decimal | None,
    notice: bool,
) -> None:
    """An explicit zero says no qualifying pay; no June payment, no notice."""
    request = replace(
        _req(month),
        ccnl_id="tessile-pmi-uniontessile",
        level_code="5",
        employment_period=EmploymentPeriod(_OLD),
        qualifying_second_level_paid=paid,
        employer=replace(_req(month).employer, second_level_premium=premium),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert [
        issue
        for issue in equalisation_issues(ctx)
        if issue and issue.code == "equalisation_qualifying_pay_unstated"
    ] == ([_OFFSET_NOTICE] if notice else [])


def test_every_element_due_is_named_in_the_issues() -> None:
    """Two elements of the same month: each issue lists both codes."""
    ctx = build_context(_req(11), bundled_repository(), bundled_policies())
    first, second = (
        EqualisationElement(
            code=code,
            yearly=Decimal(120),
            paid_in_month=11,
            worked_days=True,
            employer_option=True,
            provenance=RuleProvenance(status=ProvenanceStatus.MISSING, note="test"),
        )
        for code in ("first", "second")
    )
    ccnl = ctx.contract.ccnl
    params = ccnl.parameters.model_copy(
        update={"equalisation_element": first, "equalisation_elements": (second,)}
    )
    request = replace(
        ctx.request,
        employer=replace(ctx.request.employer, second_level_premium=False),
        employment_period=EmploymentPeriod(_OLD),
        prior_year=PriorYearTaxFacts(),
    )
    ctx = replace(
        ctx,
        request=request,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
    )
    unstated = replace(ctx, request=replace(request, employment_period=None))

    messages = [i.message for i in equalisation_issues(ctx) if i is not None]
    messages += [i.message for i in equalisation_issues(unstated) if i is not None]

    assert len(messages) == 4
    assert all("(first, second)" in message for message in messages)


def test_a_termination_reads_the_period_that_the_run_settles() -> None:
    """Paid in June for the year from July: hired in July, leaving in September.

    The termination run settles the new period, so the element is served
    there and its settlement is asked; the completed period was not.
    """
    ctx = build_context(_req(9), bundled_repository(), bundled_policies())
    element = EqualisationElement(
        code="yearly",
        yearly=Decimal(120),
        paid_in_month=6,
        reference_from_month=7,
        employer_option=True,
        deduct_individual=False,
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING, note="test"),
    )
    ccnl = ctx.contract.ccnl
    params = ccnl.parameters.model_copy(update={"equalisation_element": element})
    ctx = replace(
        ctx,
        request=replace(
            ctx.request,
            employer=replace(ctx.request.employer, second_level_premium=False),
            employment_period=EmploymentPeriod(date(2026, 7, 1), date(2026, 9, 30)),
        ),
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
        payment=replace(
            ctx.payment,
            run_id=replace(ctx.payment.run_id, kind=RunKind.TERMINATION),
        ),
    )

    assert [issue.code for issue in equalisation_issues(ctx) if issue] == [
        "guarantee_element_settlement_unstated"
    ]


@pytest.mark.parametrize(
    ("month", "only", "lost", "asked"),
    [
        (4, True, None, True),
        (4, True, 0, False),
        (4, False, None, False),
        (3, True, None, False),
    ],
    ids=["asked", "stated", "no-such-clause", "another-month"],
)
@pytest.mark.parametrize("bargaining", [False, None])
def test_the_months_lost_are_a_notice(
    month: int, *, only: bool, lost: int | None, asked: bool, bargaining: bool | None
) -> None:
    """Telecomunicazioni art. 56 c. 3: every month counts until the fact is stated."""
    base = _req(month)
    ctx = build_context(
        replace(
            base,
            ccnl_id="telecomunicazioni-asstel",
            level_code="C1",
            employer=replace(base.employer, second_level_premium=bargaining),
            employment_period=EmploymentPeriod(_OLD),
            prior_year=PriorYearTaxFacts(
                pay_above_ccnl=Decimal(0), unprotected_absence_months=lost
            ),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    ccnl = ctx.contract.ccnl
    element = ccnl.parameters.equalisation_element
    assert element is not None
    params = ccnl.parameters.model_copy(
        update={
            "equalisation_element": element.model_copy(
                update={"protected_months_only": only}
            )
        }
    )
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"parameters": params})
        ),
    )

    issues = [issue for issue in equalisation_issues(ctx) if issue]

    assert issues == (
        [
            CalculationIssue(
                code="unprotected_absence_months_unknown",
                capability="base_salary",
                message=(
                    "the element (EGR) has a twelfth for each month worked in the "
                    "year before, and a month with at most 15 days of work for an "
                    "absence the clause does not protect is not one: the run takes "
                    "every month as worked; state "
                    "PriorYearTaxFacts.unprotected_absence_months"
                ),
                fact="unprotected_absence_months",
                status=CalculationStatus.PROVISIONAL,
                blocks=False,
            )
        ]
        if asked
        else []
    )
