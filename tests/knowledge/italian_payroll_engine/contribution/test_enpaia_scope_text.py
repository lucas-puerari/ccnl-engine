"""ENPAIA contribution shares and enrollment in the agricultural agreements."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_ENROLLED = frozenset({"enpaia_enrolled"})


@pytest.mark.parametrize(
    ("agreement", "level", "base", "shares"),
    [
        (
            "cooperative-consorzi-agricoli",
            "4",
            "1719.73",
            ("25.80", "8.60", "42.99", "8.60", "103.18", "7.57"),
        ),
        (
            "consorzi-di-bonifica-snebi",
            "A134",
            "2055.79",
            ("30.84", "10.28", "51.39", "10.28", "0.00", "4.11"),
        ),
        (
            "organizzazioni-allevatori-aia",
            "2/1",
            "2028.26",
            ("30.42", "10.14", "50.71", "10.14", "121.70", "8.92"),
        ),
    ],
)
def test_hand_computed_enpaia_shares(
    agreement: str, level: str, base: str, shares: tuple[str, ...]
) -> None:
    """Use cash pay x 1.5%, 0.5%, 2.5%, 0.5%, and 6% or zero for TFR.

    Add 4% of the unrounded total shares (11% or 5%) on the employer side.
    """
    result = commercio_run(
        ccnl_id=agreement,
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        roles=_ENROLLED if agreement == "organizzazioni-allevatori-aia" else None,
    )
    expected_base = Decimal(base)
    assert result.period_gross == expected_base
    components = tuple(
        c
        for c in result.contribution_breakdown.components
        if c.name.startswith("occupational_")
    )
    assert [c.name.removeprefix("occupational_") for c in components] == [
        "pension_employee",
        "injury_employee",
        "pension_employer",
        "injury_employer",
        "tfr_employer",
        "surcharge_employer",
    ]
    assert all(c.base == expected_base for c in components[:-1])
    assert tuple(c.amount for c in components) == tuple(map(Decimal, shares))


@pytest.mark.parametrize(
    ("agreement", "level", "category"),
    [
        ("cooperative-consorzi-agricoli", "4", WorkerCategory.OPERAIO),
        ("consorzi-di-bonifica-snebi", "D100", WorkerCategory.OPERAIO),
        ("organizzazioni-allevatori-aia", "2/1", WorkerCategory.IMPIEGATO),
    ],
)
def test_uncovered_worker_has_no_fund(
    agreement: str, level: str, category: WorkerCategory
) -> None:
    """Agreement coverage alone does not enroll this worker."""
    result = commercio_run(ccnl_id=agreement, level_code=level, category=category)
    assert not any(
        c.name.startswith("occupational_")
        for c in result.contribution_breakdown.components
    )
