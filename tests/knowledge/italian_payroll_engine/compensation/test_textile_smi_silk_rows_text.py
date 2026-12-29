"""SMI signed 2022 PDF pp. 149-150, 173-175, silk classification and award.

The 2026 minimum is EUR 1,469.68 at level 1, EUR 1,760.02 at level 2,
and EUR 1,853.17 at level 3 (renewal p. 37). Marked level-1 jobs pass
at nine completed months and weaving at level 2 passes at eighteen.
The annual level-2 silk award is EUR 778.82: its 20% instalment is
778.82 x 20% / 12 = EUR 12.98 monthly; 40% is EUR 25.96. An incumbent
keeps the individually frozen company amount, here EUR 42.00 monthly.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(level: str, role: str, hired: date, **extra: object) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code=level,
        roles=frozenset({role}),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        **extra,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(
    ("role", "level", "started", "expected"),
    [
        ("silk_sampling", "1", date(2025, 7, 1), "1469.68"),
        ("silk_sampling", "1", date(2025, 5, 1), "1760.02"),
        ("silk_weaving", "2", date(2024, 10, 1), "1760.02"),
        ("silk_weaving", "2", date(2024, 9, 1), "1853.17"),
    ],
)
def test_marked_silk_jobs_advance_only_after_level_tenure(
    role: str, level: str, started: date, expected: str
) -> None:
    """The dated role and completed months select the new monthly minimum."""
    worker = _worker(level, role, started, level_started_on=started)
    result = regular_period(employment=worker, year=2026, month=3)
    assert [
        item.amount for item in result.pay_items if item.kind == "base_salary_earning"
    ] == [Decimal(expected)]


@pytest.mark.parametrize(
    ("hired", "expected"),
    [
        (date(2025, 4, 1), []),
        (date(2025, 3, 1), [Decimal("12.98")]),
        (date(2024, 9, 1), [Decimal("25.96")]),
    ],
)
def test_new_silk_hire_annual_award_progresses_by_service(
    hired: date, expected: list[Decimal]
) -> None:
    """Only hires without prior receipt take the silk-award tiers.

    2022 pp. 174-175: hires without prior receipt get 0% in months
    1-12, then 20% in 13-18, 40% in 19-24, 60% in 25-30,
    80% in 31-36 and 100% from month 37. Prior recipients get the
    full 778.82 / 12 = 64.90 from hire; month 13 here pays 12.98.
    """
    result = regular_period(
        employment=_worker("2", "silk_award_new_hire", hired), year=2026, month=3
    )
    assert [
        item.amount.quantize(Decimal("0.01"))
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning" and "SILK_AWARD_" in item.item_id
    ] == expected


def test_previous_recipient_receives_full_silk_award_on_hire() -> None:
    """Pp. 173-175: EUR 778.82 / 12 = EUR 64.90 in the first month."""
    result = regular_period(
        employment=_worker("2", "silk_award_previous_hire", date(2026, 3, 1)),
        year=2026,
        month=3,
    )
    assert [
        item.amount.quantize(Decimal("0.01"))
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning"
        and "SILK_AWARD_PREVIOUS" in item.item_id
    ] == [Decimal("64.90")]


def test_frozen_company_silk_award_is_an_individual_element() -> None:
    """The 31 March 2000 company figure, not the later level table, persists."""
    worker = _worker(
        "2",
        "silk_award_incumbent",
        date(1999, 1, 1),
        individual_elements=(
            IndividualElement(
                code="silk_award_frozen", monthly=Decimal("42.00"), absorbable=False
            ),
        ),
    )
    result = regular_period(employment=worker, year=2026, month=3)
    assert [
        item.amount for item in result.pay_items if "silk_award_frozen" in item.item_id
    ] == [Decimal("42.00")]
