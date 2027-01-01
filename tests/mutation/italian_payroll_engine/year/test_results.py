"""What the results of a year say about the payments of the call.

A Commercio 4th-level impiegato hired on 1 January 2026: fourteen payments.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.assurance.models import (
    BlockerCode,
    CoverageStatus,
    EvidenceStatus,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from italian_payroll_engine.year.tax_year.closing.rules import close_tax_year
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from italian_payroll_engine.year.tax_year.services import calculate_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.year.results import (
        CompetenceYearResult,
        TaxYearResult,
    )

_LATE = {
    "2026-12-regular": date(2027, 1, 20),
    "2026-12-thirteenth": date(2027, 1, 20),
}


def _competence(limit: int | None = None, **changes: object) -> CompetenceYearResult:
    return calculate_competence_year(
        replace(year(commercio_l4()), **changes),  # type: ignore[arg-type]
        repo=bundled_repository(),
        resolver=bundled_policies(),
        limit=limit,
    )


@pytest.fixture(scope="module")
def whole() -> CompetenceYearResult:
    """Return the fourteen payments of 2026.

    Returns:
        The result of the competence year.
    """
    return _competence()


def test_a_year_of_no_payment_is_never_payable() -> None:
    """Nothing computed: nothing covered, no rule read."""
    nothing = _competence(limit=0)

    assurance = nothing.assurance

    assert assurance.coverage is CoverageStatus.INCOMPLETE
    assert assurance.evidence is EvidenceStatus.MISSING
    assert [b.code for b in assurance.blockers] == [BlockerCode.RULE_SOURCE_WEAK]
    assert nothing.is_payable is False
    assert nothing.rulesets == ()


def test_the_year_is_payable_when_each_payment_is(
    whole: CompetenceYearResult,
) -> None:
    """Each answer of the year is the one all its payments give."""
    runs = whole.period_results

    assert whole.is_payable is all(r.is_payable for r in runs)
    assert whole.is_net_pay_payable is all(r.is_net_pay_payable for r in runs)
    assert whole.is_employer_cost_complete is all(
        r.is_employer_cost_complete for r in runs
    )


def test_each_ruleset_read_is_listed_once(whole: CompetenceYearResult) -> None:
    """The union of the rulesets of the payments."""
    read = {r.id for run in whole.period_results for r in run.assurance.rulesets}
    listed = [r.id for r in whole.rulesets]

    assert "ccnl/commercio-confcommercio" in listed
    assert sorted(listed) == sorted(read)


def test_the_remittance_sums_the_entries_of_every_payment(
    whole: CompetenceYearResult,
) -> None:
    """IRPEF withheld under 1001 over fourteen payments."""
    withheld = sum(
        (
            entry.amount
            for run in whole.period_results
            for entry in run.ledger_entries
            if entry.account is AccountKind.ORDINARY_TAX
            and entry.remittance_code == "1001"
        ),
        Decimal(0),
    )
    (line,) = (
        found
        for found in whole.remittance_summary()
        if found.account is AccountKind.ORDINARY_TAX and found.remittance_code == "1001"
    )

    assert withheld > 0
    assert line.amount == withheld


def test_the_conguaglio_of_a_year_is_named_once(
    whole: CompetenceYearResult,
) -> None:
    """The last payment settles it, and it is listed once."""
    assert whole.conguagli == (whole.closing_state.cash.payments[-1],)


def test_a_year_of_no_payment_settles_nothing() -> None:
    """No payment, no conguaglio."""
    assert _competence(limit=0).conguagli == ()


def test_a_settled_year_opens_the_next_one(whole: CompetenceYearResult) -> None:
    """The payments of 2026 leave the state of 2027."""
    opening = whole.next_opening_state

    assert opening == close_tax_year(whole.closing_state)
    assert opening.cash.payments == ()


def test_a_year_not_settled_carries_its_closing_state() -> None:
    """One payment of fourteen: the tax year is still open."""
    one = _competence(limit=1)

    assert one.next_opening_state == one.closing_state
    assert len(one.next_opening_state.cash.payments) == 1


def test_a_tax_year_result_opens_the_next_tax_year() -> None:
    """The state after ``close_tax_year`` of its closing one."""
    result: TaxYearResult = calculate_tax_year(
        TaxYearPlan(2026, (year(commercio_l4()),)),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert result.next_opening_state == close_tax_year(result.closing_state)
    assert result.next_opening_state.cash.payments == ()


def test_late_payments_are_computed_after_their_own_tax_year_is_done() -> None:
    """Twelve paid in 2026; resumed, the two paid in January 2027 follow."""
    first = _competence(limit=12, payment_dates=_LATE)

    rest = _competence(payment_dates=_LATE, opening_state=first.closing_state)

    assert [r.payment_date for r in rest.period_results] == [
        date(2027, 1, 20),
        date(2027, 1, 20),
    ]


@pytest.mark.parametrize(
    ("inail_stated", "payable", "cost_complete"),
    [(True, True, True), (False, False, False)],
)
def test_an_unstated_inail_rate_leaves_the_cost_short_and_not_the_net(
    inail_stated: bool, payable: bool, cost_complete: bool
) -> None:
    """The premium is the employer's: the net pay of the year stays reliable."""
    employer = replace(year(commercio_l4()).employer, permit_carryover=True)
    if not inail_stated:
        employer = replace(employer, inail_rate=None)

    result = _competence(limit=1, employer=employer)

    assert result.is_payable is payable
    assert result.is_net_pay_payable is True
    assert result.is_employer_cost_complete is cost_complete
