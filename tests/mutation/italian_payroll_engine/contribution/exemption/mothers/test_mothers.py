"""The exemption of the IVS share of a working mother of three or more.

INPS circ. 27/2024: 100% of the worker's IVS up to 250 EUR a month, "8,06
euro (€ 250/31) per ogni giorno di fruizione" when the employment starts
or ends in the month, not cut for part time.  A commercio 4 worker pays
9.19% IVS on 1,784: 163.95, all exempted; her taxable income rises by it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, InvalidInputError
from italian_payroll_engine.contribution.exemption.inputs import MothersExemption
from italian_payroll_engine.contribution.exemption.mothers.services import (
    MOTHERS_COMPONENT,
    mother_cap,
    mothers_decisions,
    with_mother_exemption,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.events import BonusEvent, NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.mutation.italian_payroll_engine.contribution.exemption.builders import (
    exemption_context,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_YOUNGEST = date(2015, 4, 2)


def _run(
    exemption: MothersExemption | None,
    *,
    hired: date = date(2025, 1, 1),
    month: int = 1,
    contract: Permanent | FixedTerm | None = None,
    events: tuple[WorkEvent, ...] = (),
    prior_year: PriorYearTaxFacts = RENEWAL_WAIVED,
) -> PeriodResult:
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        seniority=new_hire(),
        employment_period=EmploymentPeriod(hired),
        contract_type=contract or Permanent(),
        mothers_exemption=exemption,
    )
    return regular_period(
        employment=employment,
        month=month,
        current_year=employment_only(),
        events=events,
        prior_year=prior_year,
    )


def _exempted(result: PeriodResult) -> Decimal:
    return -sum(
        (
            c.amount
            for c in result.contribution_breakdown.components
            if c.name == MOTHERS_COMPONENT
        ),
        Decimal(0),
    )


def test_the_whole_ivs_share_is_exempted() -> None:
    """163.95 of IVS below the 250.00 cap: the employee pays the rest only."""
    plain = _run(None)
    result = _run(MothersExemption(_YOUNGEST))
    ivs = next(
        c for c in plain.contribution_breakdown.components if c.name == "ivs_employee"
    )
    assert _exempted(result) == ivs.amount
    employee = result.contribution_breakdown.employee
    assert employee == plain.contribution_breakdown.employee - ivs.amount
    assert result.period_net > plain.period_net
    (decision,) = (
        d for d in result.decisions if d.reason_code == "mothers_ivs_exemption_applied"
    )
    assert dict(decision.inputs) == {"cap": "250", "code": "ELA3"}
    assert decision.amount == ivs.amount


def test_a_hire_in_the_month_takes_its_days() -> None:
    """Hired on 22 January 2026: 10 days at 8.06, cap 80.60."""
    result = _run(MothersExemption(_YOUNGEST), hired=date(2026, 1, 22))
    assert _exempted(result) <= Decimal("80.60")
    (decision,) = (
        d for d in result.decisions if d.reason_code == "mothers_ivs_exemption_applied"
    )
    assert decision.inputs["cap"] == "80.60"


@pytest.mark.parametrize(
    "youngest",
    [date(2007, 12, 31), date(2007, 12, 1)],
    ids=["eighteen-in-december-2025", "eighteen-on-the-first"],
)
def test_it_ends_with_the_month_the_youngest_turns_eighteen(youngest: date) -> None:
    """The youngest turned eighteen in December 2025: January takes none."""
    result = _run(MothersExemption(youngest))
    assert _exempted(result) == 0
    assert not [d for d in result.decisions if d.capability == "contribution_exemption"]


def test_the_month_of_the_eighteenth_birthday_is_exempted() -> None:
    """Eighteen on 31 January 2026: January is still exempted."""
    assert _exempted(_run(MothersExemption(date(2008, 1, 31)))) > 0


def test_a_fixed_term_contract_is_rejected() -> None:
    """Permanent contracts only."""
    with pytest.raises(InvalidInputError, match="permanent"):
        _run(MothersExemption(_YOUNGEST), contract=FixedTerm())


def test_the_cap_binds_and_nothing_without_ivs() -> None:
    """300.00 of IVS: 250.00 exempted; no IVS component: unchanged."""
    ivs = ContributionComponent(
        "ivs_employee", Decimal(3000), Decimal("0.1"), Decimal(300)
    )
    breakdown = ContributionBreakdown(Decimal(300), Decimal(0), (ivs,))
    cut = with_mother_exemption(Decimal(250), breakdown)
    assert cut.employee == 50
    empty = ContributionBreakdown(Decimal(0), Decimal(0), ())
    assert with_mother_exemption(Decimal(250), empty) is empty
    assert with_mother_exemption(None, breakdown) is breakdown


def test_the_birth_day_must_be_a_date() -> None:
    """A string is rejected."""
    with pytest.raises(InvalidInputError, match="youngest_child_born_on"):
        MothersExemption("2015-04-02")  # type: ignore[arg-type]


def test_domestic_work_is_rejected() -> None:
    """The circular leaves domestic work out."""
    employment = Employment(
        ccnl_id="lavoro-domestico-non-convivente",
        level_code="CS",
        seniority=new_hire(),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        weekly_hours=WeeklyHours(Decimal(25)),
        full_time_weekly_hours=WeeklyHours(Decimal(25)),
        contract_type=Permanent(),
        mothers_exemption=MothersExemption(_YOUNGEST),
    )
    with pytest.raises(InvalidInputError, match="domestic"):
        regular_period(
            employment=employment,
            current_year=employment_only(),
            contributable_hours=ContributableHours(Decimal(108)),
        )


@pytest.mark.parametrize(
    ("exemption", "inps", "share"),
    [(None, "587.94", "207.74"), (MothersExemption(_YOUNGEST), "337.94", "119.41")],
    ids=["plain", "exempted"],
)
def test_the_notice_shares_the_exemption(
    exemption: MothersExemption | None, inps: str, share: str
) -> None:
    """The indemnity is taxed net of the INPS the worker pays on it.

    2,129.25 of the 6,026 of the run: 587.94 x 2,129.25 / 6,026 = 207.74,
    and with the 250.00 of the exemption 337.94 x 2,129.25 / 6,026 = 119.41.
    """
    hired, end = date(2018, 1, 1), date(2026, 3, 31)
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(
            hired, end, ended_by=TerminationCause.DISMISSAL, just_cause=False
        ),
        contract_type=Permanent(),
        mothers_exemption=exemption,
    )

    result = regular_period(
        employment=employment, month=3, events=(NoticeIndemnityEvent(end),)
    )

    (tax,) = (d.inputs for d in result.decisions if "indemnity" in d.inputs)
    assert result.contribution_breakdown.employee == Decimal(inps)
    assert tax["indemnity"] == Decimal("2129.25")
    assert tax["employee_inps"] == Decimal(share)
    assert result.closing_state.cash.earnings.taxable == Decimal("6025.65") - Decimal(
        inps
    ) - (Decimal("2129.25") - Decimal(share))


def test_the_productivity_bonus_shares_the_exemption() -> None:
    """3,000 of the 4,784 of the run: 217.75 x 3,000 / 4,784 = 136.55 of INPS.

    The ordinary pay takes the other 81.20: 1,783.75 - 81.20 = 1,702.55.
    """
    bonus = BonusEvent(date(2026, 3, 31), Decimal(3000), kind="productivity_bonus")

    result = _run(
        MothersExemption(_YOUNGEST),
        month=3,
        events=(bonus,),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(20000)),
    )

    assert result.contribution_breakdown.employee == Decimal("217.75")
    assert result.closing_state.cash.earnings.taxable == Decimal("1702.55")


@pytest.mark.parametrize(
    ("competence", "cap"),
    [
        (date(2023, 12, 1), None),
        (date(2024, 1, 1), Decimal(250)),
        (date(2026, 12, 1), Decimal(250)),
        (date(2027, 1, 1), None),
    ],
)
def test_the_pay_periods_of_2024_to_2026(competence: date, cap: Decimal | None) -> None:
    """L. 213/2023 art. 1 c. 180: January 2024 to December 2026."""
    exemption = MothersExemption(date(2020, 1, 1))
    ctx = exemption_context(competence, mothers_exemption=exemption)
    assert mother_cap(ctx) == cap


@pytest.mark.parametrize(
    ("period", "cap"),
    [
        (None, "250"),
        (EmploymentPeriod(date(2025, 1, 1)), "250"),
        (EmploymentPeriod(date(2025, 1, 1), date(2026, 1, 10)), "80.60"),
    ],
    ids=["no-period", "whole-month", "left-on-the-10th"],
)
def test_an_employment_that_ends_takes_its_days(
    period: EmploymentPeriod | None, cap: str
) -> None:
    """8.06 a day of employment: 10 days are 80.60."""
    ctx = exemption_context(
        mothers_exemption=MothersExemption(_YOUNGEST), employment_period=period
    )
    assert mother_cap(ctx) == Decimal(cap)


@pytest.mark.parametrize(
    ("contract", "domestic"),
    [(FixedTerm(), False), (Permanent(), True)],
    ids=["fixed-term", "domestic"],
)
def test_a_rejection_names_the_feature(
    contract: Permanent | FixedTerm, domestic: bool
) -> None:
    """Both rejections are about the contribution exemption."""
    ctx = exemption_context(
        mothers_exemption=MothersExemption(_YOUNGEST), contract_type=contract
    )
    if domestic:
        ctx.contract.year_rules.inps = None  # type: ignore[misc]
    with pytest.raises(InvalidInputError) as caught:
        mother_cap(ctx)
    assert caught.value.feature == "contribution_exemption"


def test_a_zero_ivs_share_adds_no_component() -> None:
    """Nothing to exempt: the breakdown is left as it is."""
    ivs = ContributionComponent("ivs_employee", Decimal(0), Decimal("0.1"), Decimal(0))
    breakdown = ContributionBreakdown(Decimal(0), Decimal(0), (ivs,))
    assert with_mother_exemption(Decimal(250), breakdown) is breakdown


def test_the_exemption_component_reverses_the_ivs_rate() -> None:
    """The component is the IVS on the same base at the opposite rate."""
    ivs = ContributionComponent(
        "ivs_employee", Decimal(1000), Decimal("0.1"), Decimal(100)
    )
    breakdown = ContributionBreakdown(Decimal(100), Decimal(0), (ivs,))
    component = with_mother_exemption(Decimal(250), breakdown).components[-1]
    assert (component.base, component.rate, component.amount) == (
        Decimal(1000),
        Decimal("-0.1"),
        Decimal(-100),
    )


def test_the_decision_of_an_uncut_breakdown_is_a_decimal_zero() -> None:
    """The amount stays a money value and the version is the tax year."""
    ctx = exemption_context(mothers_exemption=MothersExemption(_YOUNGEST))
    breakdown = ContributionBreakdown(Decimal(0), Decimal(0), ())

    (decision,) = mothers_decisions(ctx, breakdown)

    assert isinstance(decision.amount, Decimal)
    assert decision.amount == 0
    assert decision.rule_version == "2026"
