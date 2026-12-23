"""The rules a level or a category replaces, and the unstated legacy section."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus, IssueCause
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.inputs import Permanent
from ccnl_engine.sickness.variant.rules import section_issue, with_sickness_variant

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL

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

    varied = with_sickness_variant(ccnl, category, Permanent(), level).work_rules

    assert varied is not None
    assert varied.leave_rules is not None
    assert varied.leave_rules.default_annual_days == days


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
