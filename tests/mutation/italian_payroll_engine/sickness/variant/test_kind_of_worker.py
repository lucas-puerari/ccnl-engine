"""The rules a level or a category replaces, and the unstated legacy section."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.sickness.variant.rules import (
    _apprentice_rules,
    _with_injury_of_kind,
    _with_leave_of_kind,
    section_issue,
    with_sickness_variant,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_COMMERCIO = load_ccnl("commercio-confcommercio")
_IMPIEGATO, _OPERAIO = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO


def _with(**update: Any) -> CCNL:  # noqa: ANN401 - fields of the work rules
    work = _COMMERCIO.work_rules
    assert work is not None
    return _COMMERCIO.model_copy(update={"work_rules": work.model_copy(update=update)})


@pytest.mark.parametrize(
    ("level", "category", "days"),
    [
        ("4", _IMPIEGATO, 31),
        ("4", None, 31),
        ("5", _IMPIEGATO, 32),
        (None, _IMPIEGATO, 32),
        ("5", _OPERAIO, 30),
        (None, None, 30),
    ],
)
def test_the_leave_of_the_level_then_of_the_category(
    level: str | None, category: WorkerCategory | None, days: int
) -> None:
    """The level comes first, then the category, then the general rule."""
    work = _COMMERCIO.work_rules
    assert work is not None
    assert work.leave_rules is not None
    general, of_level, of_category = (
        work.leave_rules.model_copy(update={"default_annual_days": n})
        for n in (30, 31, 32)
    )
    ccnl = _with(
        leave_rules=general,
        leave_rules_by_level={"4": of_level},
        leave_rules_by_category={_IMPIEGATO: of_category},
    )

    varied = _with_leave_of_kind(ccnl, category, level).work_rules

    assert varied is not None
    assert varied.leave_rules is not None
    assert varied.leave_rules.default_annual_days == days


@pytest.mark.parametrize(
    ("track", "category", "carenza", "excluded"),
    [
        ("revisione_legale_24_mesi", _OPERAIO, "0.9", False),
        ("consulenza_24_mesi", _OPERAIO, "0.7", True),
        ("consulenza_24_mesi", _IMPIEGATO, "0.6", True),
        (None, None, "0.6", True),
    ],
)
def test_the_sickness_of_the_track_the_apprentice_names(
    track: str | None, category: WorkerCategory | None, carenza: str, *, excluded: bool
) -> None:
    """A track of qualified sickness takes the general rules, apprentices in."""
    work = _COMMERCIO.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    general = work.sickness_rules.model_copy(
        update={
            "carenza_integration_rate": Decimal("0.9"),
            "apprentices_excluded": True,
        }
    )
    ccnl = _with(
        sickness_rules=general,
        apprentice_sickness_rules=general.model_copy(
            update={"carenza_integration_rate": Decimal("0.6")}
        ),
        apprentice_sickness_rules_by_category={
            _OPERAIO: general.model_copy(
                update={"carenza_integration_rate": Decimal("0.7")}
            )
        },
    )
    assert ccnl.work_rules is not None

    rules = _apprentice_rules(
        ccnl, ccnl.work_rules, Apprentice(3, track=track), category
    )

    assert rules is not None
    assert rules.carenza_integration_rate == Decimal(carenza)
    assert rules.apprentices_excluded is excluded


def test_percentage_track_without_qualified_sickness_uses_the_apprentice_rule() -> None:
    """A matching percentage track does not imply the qualification flag."""
    ccnl = load_ccnl("edilizia-ance")
    work = ccnl.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    apprentice_rule = work.sickness_rules.model_copy(
        update={
            "carenza_integration_rate": Decimal("0.60"),
        }
    )
    work = work.model_copy(update={"apprentice_sickness_rules": apprentice_rule})
    assert (
        _apprentice_rules(ccnl, work, Apprentice(3, track="standard"), None)
        is apprentice_rule
    )


def test_a_track_of_qualified_sickness_without_general_rules() -> None:
    """With no general rule the apprentice keeps the one of the apprentices."""
    ccnl = _with(sickness_rules=None)
    apprentice = Apprentice(3, track="revisione_legale_24_mesi")

    varied = with_sickness_variant(ccnl, None, apprentice, "2").work_rules

    assert varied is not None
    assert ccnl.work_rules is not None
    assert varied.sickness_rules == ccnl.work_rules.apprentice_sickness_rules


@pytest.mark.parametrize("apprentice", [False, True])
def test_injury_uses_the_apprentice_clause_before_the_level(
    *, apprentice: bool
) -> None:
    """The level's advance rule applies unless the apprentice clause displaces it."""
    ccnl = load_ccnl("turismo-federalberghi")
    work = ccnl.work_rules
    assert work is not None
    assert work.insured_absence is not None
    injury = work.insured_absence.injury
    assert injury is not None
    level = injury.model_copy(update={"advanced": True})
    training = injury.model_copy(update={"advanced": False})
    ccnl = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "injury_rules_by_level": {"4": level},
                    "apprentice_injury_rules": training,
                }
            )
        }
    )
    varied = _with_injury_of_kind(ccnl, None, "4", apprentice=apprentice).work_rules

    assert varied is not None
    assert varied.insured_absence is not None
    assert varied.insured_absence.injury is (training if apprentice else level)


def test_the_unstated_section_names_its_fact() -> None:
    """The issue asks the caller for the section of the employer."""
    assert section_issue() == CalculationIssue(
        code="missing_fact",
        message="The CCNL pays sickness by the section of the employer "
        "(EmployerProfile.legacy_section_applicable), which is not stated: "
        "the run pays the section in force, not the legacy one.",
        status=CalculationStatus.INCOMPLETE,
        fact="legacy_section_applicable",
        capability="sickness",
        cause=IssueCause.FACT,
    )
