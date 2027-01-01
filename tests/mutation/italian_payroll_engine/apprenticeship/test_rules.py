"""Apprenticeship pay chain components and rule selection."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.coverage.models import CoverageNote
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.apprenticeship.rules import (
    MIDPOINT_VARIANT,
    _apprentice_chain,
    _midpoint_chain,
    _underclass_track_chain,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.inputs import Apprentice

_DAY = date(2026, 9, 1)


def _allowance(code: str, amount: str, threshold: int | None = None) -> Allowance:
    return Allowance(
        code=code,
        description=code,
        monthly=TimeSeries.model_validate({
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": amount}
            ]
        }),
        service_months_threshold=threshold,
    )


def test_midpoint_adds_half_a_destination_only_allowance() -> None:
    """A 40 allowance only at the destination contributes 20 to the midpoint."""
    ccnl = load_ccnl("legno-arredamento-federlegno")
    destination = ccnl.level_by_code("AE4").model_copy(
        update={"fixed_allowances": (_allowance("extra", "40"),)}
    )
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
    result = _midpoint_chain(chain, ccnl, destination, frozenset(), _DAY, None)
    assert [(a.code, v) for a, v in result.allowances] == [("extra", Decimal("20.00"))]


def test_midpoint_includes_destination_allowance_after_service_threshold() -> None:
    """At 24 months a destination allowance of 40 contributes half."""
    ccnl = load_ccnl("legno-arredamento-federlegno")
    destination = ccnl.level_by_code("AE4").model_copy(
        update={"fixed_allowances": (_allowance("service", "40", 24),)}
    )
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())
    result = _midpoint_chain(chain, ccnl, destination, frozenset(), _DAY, 24)
    assert [(a.code, v) for a, v in result.allowances] == [
        ("service", Decimal("20.00"))
    ]


def test_midpoint_records_declared_limitation() -> None:
    """The midpoint retains earlier limitations and adds the declared variant."""
    ccnl = load_ccnl("legno-arredamento-federlegno")
    note = CoverageNote.model_validate({
        "kind": "simplification",
        "text": "Midpoint components are uncertain.",
        "capability": "apprenticeship",
        "monetary_impact": "unknown",
        "limitation": {
            "variant": MIDPOINT_VARIANT,
            "remediation": "Verify components.",
        },
    })
    ccnl = ccnl.model_copy(
        update={"coverage": ccnl.coverage.model_copy(update={"notes": (note,)})}
    )
    chain = MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(0),
        allowances=(),
        limitations=("previous",),
    )
    result = _midpoint_chain(
        chain, ccnl, ccnl.level_by_code("AE4"), frozenset(), _DAY, None
    )
    assert result.limitations == (
        "previous",
        "legno-arredamento-federlegno/apprenticeship_midpoint_components",
    )


def test_underclass_passes_service_to_paid_level() -> None:
    """An allowance at the paid level is active at its 24-month threshold."""
    ccnl = load_ccnl("legno-arredamento-federlegno")
    paid = ccnl.level_by_code("AE3")
    changed = paid.model_copy(
        update={"fixed_allowances": (_allowance("service", "40", 24),)}
    )
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                changed if lv.code == paid.code else lv for lv in ccnl.levels
            )
        }
    )
    track = next(
        t
        for t in ccnl.apprenticeship
        if isinstance(t, ApprenticeshipUnderClassification)
        and "AE4" in t.destination_levels
    )
    chain, _, _ = _underclass_track_chain(
        ccnl,
        ccnl.level_by_code("AE4"),
        track,
        0,
        1,
        0,
        frozenset(),
        _DAY,
        worker_category=None,
        seniority_months=24,
    )
    assert [(a.code, v) for a, v in chain.allowances] == [("service", Decimal(40))]


def test_underclass_passes_service_to_midpoint_destination() -> None:
    """At the midpoint the destination-only service allowance contributes 20."""
    ccnl = load_ccnl("legno-arredamento-federlegno")
    destination = ccnl.level_by_code("AE4").model_copy(
        update={"fixed_allowances": (_allowance("service", "40", 24),)}
    )
    chain, _, _ = _apprentice_chain(
        ccnl, destination, Apprentice(30), 0, frozenset(), _DAY, seniority_months=24
    )
    assert {a.code: v for a, v in chain.allowances}["service"] == Decimal("20.00")


def test_percentage_track_keeps_whole_elements_unscaled() -> None:
    """A named whole element is paid in full even during percentage training."""
    ccnl = load_ccnl("edilizia-ance")
    level = ccnl.level_by_code("2")
    level = level.model_copy(update={"fixed_allowances": (_allowance("whole", "40"),)})
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                level if lv.code == level.code else lv for lv in ccnl.levels
            ),
            "apprenticeship": tuple(
                t.model_copy(update={"whole_elements": ("whole",)})
                if t.name == "standard"
                else t
                for t in ccnl.apprenticeship
            ),
        }
    )
    chain, pct, _ = _apprentice_chain(
        ccnl,
        level,
        Apprentice(0, track="standard"),
        0,
        frozenset(),
        _DAY,
        worker_category=WorkerCategory.OPERAIO,
    )
    assert pct is not None
    assert pct < 1
    assert [
        (a.code, a.apprenticeship_pct_relevant, v) for a, v in chain.allowances
    ] == [("whole", False, Decimal(40))]


def test_category_selects_the_clerical_percentage_track() -> None:
    """Level 3 clerical apprentices use the level 2 reference track."""
    ccnl = load_ccnl("edilizia-artigianato-cna")
    chain, _, _ = _apprentice_chain(
        ccnl,
        ccnl.level_by_code("3"),
        Apprentice(0),
        0,
        frozenset(),
        date(2026, 3, 1),
        worker_category=WorkerCategory.IMPIEGATO,
    )
    assert chain.base == ccnl.level_by_code("2").base_salary.value_at(date(2026, 3, 1))


def test_group_minimum_gap_identifies_base_salary() -> None:
    """A missing group minimum reports the base salary feature."""
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    track = next(
        t
        for t in ccnl.apprenticeship
        if isinstance(t, ApprenticeshipUnderClassification) and not t.subsectors
    )
    gap = TimeSeries.model_validate({
        "periods": [
            {"valid_from": "2020-01-01", "valid_until": None, "gap_kind": "unknown"}
        ]
    })
    track = track.model_copy(
        update={"minimum_by_group": {**track.minimum_by_group, "E": gap}}
    )
    with pytest.raises(MissingRuleError) as exc:
        _underclass_track_chain(
            ccnl,
            ccnl.level_by_code("D2"),
            track,
            0,
            1,
            0,
            frozenset(),
            _DAY,
            worker_category=None,
            seniority_months=None,
        )
    assert exc.value.feature == "base_salary"


def test_category_controls_underclass_ladder() -> None:
    """A clerical ladder skipping AE3 pays AE2 one level below AE4."""
    ccnl = load_ccnl("legno-arredamento-federlegno")
    destination = ccnl.level_by_code("AE4").model_copy(update={"category": None})
    track = next(
        t
        for t in ccnl.apprenticeship
        if isinstance(t, ApprenticeshipUnderClassification)
        and "AE4" in t.destination_levels
    )
    track = track.model_copy(
        update={"skipped_levels": {WorkerCategory.IMPIEGATO: ("AE3",)}}
    )
    _, _, paid = _underclass_track_chain(
        ccnl,
        destination,
        track,
        0,
        1,
        0,
        frozenset(),
        _DAY,
        worker_category=WorkerCategory.IMPIEGATO,
        seniority_months=None,
    )
    assert paid == "AE2"
