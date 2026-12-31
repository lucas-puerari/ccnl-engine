"""Injury bands by seniority and worker category: who is in which one."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.injury.models import (
    InjuryIntegrationBand,
    InjuryRules,
    InjurySeniorityBands,
    seniority_band,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory

_WORKERS = frozenset({WorkerCategory.OPERAIO})
_CLERKS = frozenset({WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO})


def _band(
    months: int, rate: str, categories: frozenset[WorkerCategory] | None = None
) -> InjurySeniorityBands:
    return InjurySeniorityBands(
        seniority_months_from=months,
        categories=categories,
        bands=(InjuryIntegrationBand(day_from=1, rate=Decimal(rate)),),
    )


def _rules(*bands: InjurySeniorityBands) -> InjuryRules:
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    return InjuryRules.model_validate(injury.model_dump() | {"seniority_bands": bands})


@pytest.mark.parametrize(
    ("months", "category", "rate"),
    [
        (0, WorkerCategory.OPERAIO, "0.1"),
        (36, WorkerCategory.OPERAIO, "0.1"),
        (37, WorkerCategory.OPERAIO, "0.3"),
        (37, None, "0.3"),
        (None, WorkerCategory.QUADRO, "0.2"),
        (36, WorkerCategory.IMPIEGATO, "0.2"),
        (37, WorkerCategory.QUADRO, "0.4"),
    ],
)
def test_the_last_band_of_the_category(
    months: int | None, category: WorkerCategory | None, rate: str
) -> None:
    """An unknown category is an operaio, an unknown service the first band."""
    bands = (
        _band(0, "0.1", _WORKERS),
        _band(0, "0.2", _CLERKS),
        _band(37, "0.3", _WORKERS),
        _band(37, "0.4", _CLERKS),
    )
    (found,) = seniority_band(bands, months, category).bands
    assert found.rate == Decimal(rate)


@pytest.mark.parametrize(("months", "rate"), [(None, "0.2"), (0, "0.2"), (1, "0.4")])
def test_worker_rules_keep_category_and_the_first_completed_month(
    months: int | None, rate: str
) -> None:
    """Unknown seniority is month zero, not the first completed month."""
    rules = _rules(
        _band(0, "0.1", _WORKERS), _band(0, "0.2", _CLERKS), _band(1, "0.4", _CLERKS)
    )
    found = rules.for_worker(
        apprentice=False, seniority_months=months, category=WorkerCategory.QUADRO
    )
    (band,) = found.integration_bands
    assert band.rate == Decimal(rate)
    assert not found.seniority_bands


def test_fixed_term_can_use_integration_bands_that_end_at_zero() -> None:
    """The last payable band ends before the fixed-term cap can extend it."""
    rules = InjuryRules.model_validate(
        _rules().model_dump()
        | {
            "integration_bands": [
                {"day_from": 4, "rate": Decimal(1)},
                {"day_from": 49, "rate": Decimal(0)},
            ],
            "fixed_term": {"from_day": 31, "annual_max_days": 45},
        }
    )
    assert rules.fixed_term is not None
    assert rules.fixed_term.annual_max_days == 45
    assert rules.integration_bands[-1].day_from == 49


def test_a_band_of_everybody_is_for_each_category() -> None:
    """Bands with no category hold for all, from the month they name."""
    bands = (_band(0, "0.1"), _band(12, "0.2"))
    assert _rules(*bands).seniority_bands == bands
    for category in WorkerCategory:
        (found,) = seniority_band(bands, 12, category).bands
        assert found.rate == Decimal("0.2")


@pytest.mark.parametrize(
    ("bands", "message"),
    [
        ((_band(1, "0.1"),), "overlap or lack month 0 for operaio"),
        ((_band(0, "0.1"), _band(0, "0.2")), "overlap or lack month 0 for operaio"),
        (
            (_band(0, "0.1"), _band(24, "0.2"), _band(12, "0.3")),
            "overlap or lack month 0 for operaio",
        ),
        ((_band(0, "0.1", _WORKERS),), "overlap or lack month 0 for impiegato"),
        (
            (_band(0, "0.1", _WORKERS), _band(12, "0.2", _CLERKS)),
            "overlap or lack month 0 for impiegato",
        ),
        (
            (_band(0, "0.1"), _band(12, "0.2", _CLERKS)),
            "mix general and category for impiegato",
        ),
    ],
    ids=["late", "twice", "order", "nobody", "late-clerks", "mixed"],
)
def test_bands_that_leave_somebody_out_are_refused(
    bands: tuple[InjurySeniorityBands, ...], message: str
) -> None:
    """Each category needs its bands from month 0, in order and of one kind."""
    with pytest.raises(ValidationError, match=f"injury seniority bands {message}"):
        _rules(*bands)


@pytest.mark.parametrize(
    "top_up",
    [
        {"integration_rate": Decimal(1)},
        {"integration_bands": (InjuryIntegrationBand(day_from=1, rate=Decimal(1)),)},
    ],
    ids=["rate", "bands"],
)
def test_the_bands_by_service_replace_the_top_up(top_up: dict[str, object]) -> None:
    """A clause has one measure of the top-up: by service or for everybody."""
    data = _rules(_band(0, "0.1")).model_dump() | top_up
    with pytest.raises(
        ValidationError, match="injury seniority bands replace the top-up"
    ):
        InjuryRules.model_validate(data)
