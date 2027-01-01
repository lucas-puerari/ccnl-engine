"""Assurance of a year: conflicting rulesets, resumed and empty sequences."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.assurance.models import (
    BlockerCode,
)
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import (
    calculate_competence_year,
)
from italian_payroll_engine.year.tax_year.closing.rules import close_tax_year
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from italian_payroll_engine.year.tax_year.services import calculate_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.period.builders import (
    competence_year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import TaxSector
    from italian_payroll_engine.sector.models import YearRules
    from italian_payroll_engine.year.results import (
        CompetenceYearResult,
        TaxYearResult,
    )


class _RehashingRepository(BundledKnowledgeRepository):
    """Bundled rules whose tax ruleset changes hash, not version, on each read."""

    def __init__(self) -> None:
        super().__init__()
        self.reads = 0

    def load_year_rules(
        self, year: int, sector: TaxSector, num_employees: int
    ) -> YearRules:
        """Return the bundled year rules, rehashed after the first read.

        Returns:
            The year rules.
        """
        rules = super().load_year_rules(year, sector, num_employees)
        self.reads += 1
        if self.reads == 1 or rules.ruleset is None:
            return rules
        rehashed = rules.ruleset.model_copy(update={"source_hash": "f" * 64})
        return rules.model_copy(update={"ruleset": rehashed})


def test_a_ruleset_version_with_two_contents_blocks_the_year() -> None:
    """The year keeps both contents and is not payable."""
    repo = _RehashingRepository()

    year = calculate_competence_year(
        competence_year(), repo=repo, resolver=bundled_policies()
    )

    conflicts = [b for b in year.blockers if b.code is BlockerCode.RULESET_CONFLICT]
    assert repo.reads > 1
    assert len(conflicts) == 1
    hashes = {r.source_hash for r in year.rulesets if str(r) == conflicts[0].detail}
    assert len(hashes) == 2
    assert not year.is_payable


def test_a_repository_that_does_not_change_reports_no_conflict() -> None:
    """Identical rulesets read by every run are listed once."""
    year = calculate_competence_year(
        competence_year(), repo=bundled_repository(), resolver=bundled_policies()
    )

    names = [str(r) for r in year.rulesets]
    assert len(names) == len(set(names))
    assert BlockerCode.RULESET_CONFLICT not in {b.code for b in year.blockers}


def test_a_full_resume_is_not_payable_and_does_not_raise() -> None:
    """A plan resumed on its own closing state computed nothing to assess."""
    closing = calculate_competence_year(
        competence_year(), repo=bundled_repository(), resolver=bundled_policies()
    ).closing_state

    for mode in EngineMode:
        resumed = calculate_competence_year(
            replace(competence_year(), opening_state=closing),
            mode=mode,
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

        assert resumed.period_results == ()
        assert resumed.coverage.assessed == ()
        assert resumed.assurance.mode is mode
        assert not resumed.is_payable
        assert BlockerCode.RULE_SOURCE_WEAK in {b.code for b in resumed.blockers}


def test_a_year_assesses_exactly_the_payments_it_computed() -> None:
    """The assessed payments are those of the results, in payment order."""
    year = calculate_competence_year(
        competence_year(), repo=bundled_repository(), resolver=bundled_policies()
    )

    assert (
        year.coverage.assessed
        == year.closing_state.cash.payments[-len(year.coverage.assessed) :]
    )
    assert len(year.coverage.assessed) == len(year.period_results)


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
