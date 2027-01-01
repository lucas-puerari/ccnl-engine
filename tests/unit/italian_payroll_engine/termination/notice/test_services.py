"""The notice terms read from the run: pay, contract, clauses and training.

A Turismo level 4 run of November 2026 (14 payments a year), with the CCNL,
the request or a pay rule changed one at a time.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice import services
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.fixed_term.models import (
    FixedTermResignation,
)
from italian_payroll_engine.termination.notice.services import (
    NoticeTerms,
    notice_terms,
)
from italian_payroll_engine.termination.notice.training.models import (
    TrainingExtension,
)
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D = TerminationCause.DISMISSAL
_R = TerminationCause.RESIGNATION
_HIRED = date(2026, 1, 1)


def _context(ccnl_id: str = "turismo-federalberghi") -> RunContext:
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=11),
        payment_date=date(2026, 11, 27),
        ccnl_id=ccnl_id,
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(10)),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=11, year=2026),
        employment_period=EmploymentPeriod(_HIRED, None),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _requested(ctx: RunContext, **changes: object) -> RunContext:
    return replace(ctx, request=replace(ctx.request, **changes))  # type: ignore[arg-type]


def _resigned(ctx: RunContext, **changes: object) -> RunContext:
    ended = date(2026, 11, 30)
    period = EmploymentPeriod(_HIRED, ended, ended_by=_R, just_cause=False)
    return _requested(ctx, employment_period=period, **changes)


def _noticed(ctx: RunContext, **changes: object) -> RunContext:
    work = present(ctx.contract.ccnl.work_rules)
    rules = present(work.notice).model_copy(update=changes)
    work = work.model_copy(update={"notice": rules})
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": work})
    return replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))


def _rules(terms: NoticeTerms) -> NoticeRules:
    return present(terms.rules)


def test_the_elements_outside_the_tfr_include_the_average_shift_premium(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """14 of elements on 14 payments, and 24 a month of premiums with ratei.

    24 x 14 / 12 = 28, so 14 + 28 = 42.
    """

    def elements(_: object, payments: Decimal = Decimal(12)) -> Decimal:
        return payments

    monkeypatch.setattr(services, "outside_tfr", elements)
    monkeypatch.setattr(services, "shift_average_outside_tfr", lambda *_: Decimal(24))

    assert notice_terms(_context()).outside_tfr == Decimal(42)


def test_the_elements_paid_by_the_hour_are_added_to_the_monthly_pay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A CCNL that counts them adds their month to the pay."""
    monkeypatch.setattr(services, "hourly_month", lambda *_: Decimal(100))
    ctx = _context()

    counted = notice_terms(_noticed(ctx, hourly_elements=True))

    assert counted.monthly - notice_terms(ctx).monthly == Decimal(100)


def test_a_ccnl_without_work_rules_states_no_notice() -> None:
    """The terms carry no rules."""
    ctx = _context()
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": None})

    terms = notice_terms(replace(ctx, contract=replace(ctx.contract, ccnl=ccnl)))

    assert terms.rules is None


@pytest.mark.parametrize(
    ("options", "covered"),
    [({}, False), ({"seasonal_business": "seasonal"}, True)],
    ids=["ordinary", "seasonal"],
)
def test_the_closure_share_covers_a_seasonal_business(
    options: dict[str, str], covered: bool
) -> None:
    """Pubblici esercizi art. 96 and the like: the seasonal employer."""
    employer = EmployerProfile(headcount=Headcount(10), options=options)

    terms = notice_terms(_requested(_context(), employer=employer))

    assert terms.closure_covered is covered


def test_the_stated_work_pattern_is_carried() -> None:
    """A notice in scheduled hours reads it."""
    pattern = WorkPattern(months=frozenset({11}))

    terms = notice_terms(_requested(_context(), work_pattern=pattern))

    assert terms.work_pattern == pattern


def test_a_fixed_term_is_sourced_by_its_ratio_clause() -> None:
    """University art. 105 c. 4: the days come from the ratio clause."""
    ratio = present(
        present(
            present(load_ccnl("universita-aran").work_rules).notice
        ).fixed_term_contract_notice
    )
    ctx = _noticed(_context(), fixed_term_contract_notice=ratio)
    contract = FixedTerm(term_ends_on=date(2026, 12, 31))

    terms = notice_terms(_requested(ctx, contract_type=contract))

    assert terms.source == ratio.provenance.location


@pytest.mark.parametrize(
    ("stated", "expected"),
    [(None, 10), (20, 20)],
    ids=["keeps_the_extensions", "replaces_them"],
)
def test_a_fixed_term_resignation_takes_its_bands_first(
    stated: int | None, expected: int
) -> None:
    """The clause bands come before the CCNL ones, its extensions replace them."""
    own = NoticeBand(levels=("4",), causes=(_R,), days=7)
    base = _context()
    notice = present(present(base.contract.ccnl.work_rules).notice)
    clause = present(present(load_ccnl("bancari-abi").work_rules).notice).provenance
    resignation = FixedTermResignation(
        bands=(own,),
        training_extensions=None
        if stated is None
        else (TrainingExtension(levels=("4",), days=stated),),
        provenance=clause,
    )
    ctx = _noticed(
        base,
        fixed_term_resignation=resignation,
        training_extensions=(TrainingExtension(levels=("4",), days=10),),
    )
    contract = FixedTerm(term_ends_on=date(2026, 12, 31))

    terms = notice_terms(_resigned(ctx, contract_type=contract))

    assert _rules(terms).bands == (own, *notice.bands)
    assert [e.days for e in _rules(terms).training_extensions] == [expected]
    assert terms.permanent is True


def test_a_resigning_apprentice_is_read_at_the_first_level() -> None:
    """The CCNL that says so takes the level the apprenticeship started at."""
    ctx = _noticed(_context(), apprentice_resignation_initial_level=True)
    contract = Apprentice(
        months_elapsed=10, initial_level="6", training_ends_on=date(2028, 12, 31)
    )

    terms = notice_terms(_resigned(ctx, contract_type=contract))

    assert terms.level == "6"


def test_the_training_ends_in_the_month_of_competence() -> None:
    """Commercio, 36 months hired on 16 November 2023: 15 November 2026.

    The count is still at 35 months, so the end is recognised only because
    the run is of November 2026.
    """
    ctx = _requested(
        _context("commercio-confcommercio"),
        employment_period=EmploymentPeriod(date(2023, 11, 16), None),
        seniority=SeniorityFact.since(
            date(2023, 11, 16), SenioritySource.EMPLOYER_RECORDS
        ),
        contract_type=Apprentice(
            months_elapsed=35, track="livelli_2_5", suspension_days=()
        ),
    )

    assert notice_terms(ctx).training_ended_on == date(2026, 11, 15)


def test_the_share_in_the_tfr_leaves_out_the_elements_outside_it() -> None:
    """500 on a month of 1000 with 100 outside the TFR adds 450 to its base."""
    terms = NoticeTerms(
        rules=None,
        level="4",
        seniority=None,
        ended_on=None,
        ended_by=_D,
        just_cause=False,
        permanent=True,
        monthly=Decimal(1000),
        yearly_payments=Decimal(12),
        rule="notice",
        rule_version="1",
        outside_tfr=Decimal(100),
    )

    assert terms.in_tfr(Decimal(500)) == Decimal("450.00")


@pytest.mark.parametrize(
    ("hired", "level"), [(date(2025, 12, 31), "6"), (date(2026, 1, 1), "4")]
)
def test_the_first_level_is_read_up_to_the_hire_date_of_the_clause(
    hired: date, level: str
) -> None:
    """Gomma plastica keeps it for apprentices hired by 31 December 2025."""
    ctx = _noticed(
        _context(),
        apprentice_resignation_initial_level=True,
        apprentice_initial_level_until=date(2025, 12, 31),
    )
    contract = Apprentice(
        months_elapsed=10, initial_level="6", training_ends_on=date(2028, 12, 31)
    )
    period = EmploymentPeriod(hired, date(2026, 11, 30), ended_by=_R, just_cause=False)

    terms = notice_terms(
        _requested(ctx, employment_period=period, contract_type=contract)
    )

    assert terms.level == level
