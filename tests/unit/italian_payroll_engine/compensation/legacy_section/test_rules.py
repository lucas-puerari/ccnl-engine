"""The pay elements kept by the section of the employer, and their issue."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.cohort.rules import in_service_on
from italian_payroll_engine.compensation.legacy_section.rules import (
    with_section_elements,
)
from italian_payroll_engine.compensation.legacy_section.services import (
    section_element_issue,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_SLUG = "logistica-trasporto-confetra"
_ONE, _TWO = "EDR_2011", "EDR_2011_SEZIONE_SECONDA"
_DAY = date(2000, 5, 31)


def _codes(ccnl: CCNL, level: str = "3S") -> set[str]:
    return {a.code for a in ccnl.level_by_code(level).fixed_allowances}


def _with_cohort_of(ccnl: CCNL, section: bool | None) -> CCNL:
    rules = ccnl.parameters.seniority_increments
    assert rules.in_service_cohort is not None
    cohort = rules.in_service_cohort.model_copy(update={"legacy_section": section})
    rules = rules.model_copy(update={"in_service_cohort": cohort})
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": rules})
    return ccnl.model_copy(update={"parameters": parameters})


def _cohort(ccnl: CCNL) -> object:
    return ccnl.parameters.seniority_increments.in_service_cohort


@pytest.mark.parametrize(
    ("legacy", "kept", "left"),
    [(False, _ONE, _TWO), (None, _ONE, _TWO), (True, _TWO, _ONE)],
    ids=["in-force", "unstated", "legacy"],
)
def test_the_allowances_of_the_other_section_are_left_out(
    legacy: bool | None, kept: str, left: str
) -> None:
    """Every level loses the EDR and the indemnities of the other section."""
    ccnl = load_ccnl(_SLUG)
    chosen = with_section_elements(ccnl, legacy)
    cash = {"INDENNITA_CASSA", "MANEGGIO_DENARO"}
    second = {
        f"{code}_SEZIONE_SECONDA" for code in (*cash, "INDENNITA_MENSA", "REPERIBILITA")
    }
    lost = cash if legacy else second

    for level in ccnl.levels:
        expected = _codes(ccnl, level.code) - {left} - lost
        assert _codes(chosen, level.code) == expected
    assert kept in _codes(chosen)


@pytest.mark.parametrize(
    ("section", "legacy", "stays"),
    [
        (False, False, True),
        (False, None, True),
        (False, True, False),
        (True, False, False),
        (True, None, False),
        (True, True, True),
        (None, False, True),
        (None, True, True),
    ],
)
def test_the_cohort_of_the_other_section_is_left_out(
    section: bool | None, legacy: bool | None, stays: bool
) -> None:
    """The cohort stays when its section is the employer's or it has none."""
    ccnl = _with_cohort_of(load_ccnl(_SLUG), section)
    chosen = with_section_elements(ccnl, legacy)

    assert _cohort(chosen) == (_cohort(ccnl) if stays else None)


@pytest.mark.parametrize("legacy", [True, False, None])
def test_a_ccnl_without_sections_is_unchanged(legacy: bool | None) -> None:
    """The same object comes back."""
    ccnl = load_ccnl("commercio-confcommercio")

    assert with_section_elements(ccnl, legacy) is ccnl


@pytest.mark.parametrize(
    ("period", "expected"),
    [
        (None, False),
        (EmploymentPeriod(_DAY, None), True),
        (EmploymentPeriod(date(2000, 6, 1), None), False),
        (EmploymentPeriod(date(1999, 1, 1), _DAY), True),
        (EmploymentPeriod(date(1999, 1, 1), date(2000, 5, 30)), False),
    ],
    ids=["unstated", "first-day", "day-after", "last-day", "ended-before"],
)
def test_in_service_on_a_day(period: EmploymentPeriod | None, expected: bool) -> None:
    """Both ends of the employment count; no stated period is not in service."""
    assert in_service_on(period, _DAY) is expected


def _ctx(
    *,
    legacy: bool | None = None,
    elements: tuple[tuple[str, bool | None], ...] = (),
    seniority: str = "0",
    hired: date = date(1999, 1, 1),
    cohort: bool | None = False,
    no_cohort: bool = False,
) -> RunContext:
    ccnl = _with_cohort_of(load_ccnl(_SLUG), cohort)
    if no_cohort:
        ccnl = with_section_elements(ccnl, True)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                employer=SimpleNamespace(legacy_section_applicable=legacy),
                employment_period=EmploymentPeriod(hired, None),
            ),
            contract=SimpleNamespace(ccnl=ccnl),
            chain=SimpleNamespace(
                allowances=tuple(
                    (SimpleNamespace(code=c, legacy_section=s), Decimal(1))
                    for c, s in elements
                ),
                seniority=Decimal(seniority),
            ),
        ),
    )


def test_the_issue_names_the_elements_paid_as_in_force() -> None:
    """The EDR and the increments, blocking, on legacy_section_applicable."""
    issue = section_element_issue(
        _ctx(elements=((_ONE, False), ("EPA", None)), seniority="24.79")
    )

    assert issue is not None
    assert issue.message == (
        "the CCNL sets EDR_2011, the maximum of the seniority increments by the "
        "section of the employer (EmployerProfile.legacy_section_applicable), "
        "which is not stated: the run pays the section in force, not the legacy one"
    )
    assert issue.code == "missing_fact"
    assert issue.capability == "base_salary"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == "legacy_section_applicable"
    assert issue.cause is IssueCause.FACT
    assert issue.blocks


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(legacy=False, elements=((_ONE, False),), seniority="24.79"),
        _ctx(legacy=True, elements=((_ONE, False),), seniority="24.79"),
        _ctx(elements=(("EPA", None),)),
        _ctx(seniority="24.79", hired=date(2000, 6, 1)),
        _ctx(seniority="24.79", cohort=None),
        _ctx(seniority="24.79", no_cohort=True),
    ],
    ids=[
        "in-force",
        "legacy",
        "no-increment",
        "hired-after",
        "cohort-of-all",
        "no-cohort",
    ],
)
def test_no_issue_when_nothing_depends_on_the_section(ctx: RunContext) -> None:
    """A stated section, or no element of the worker by section."""
    assert section_element_issue(ctx) is None


def test_the_increments_alone_raise_the_issue() -> None:
    """A level without the EDR (4 Junior) still has the longer maximum."""
    issue = section_element_issue(_ctx(seniority="22.34"))

    assert issue is not None
    assert issue.message.startswith("the CCNL sets the maximum of the seniority")


@pytest.mark.parametrize(
    ("legacy", "of_legacy", "kept"),
    [
        (True, True, True),
        (False, True, False),
        (None, True, False),
        (False, False, True),
        (True, False, True),
    ],
    ids=["warehouses", "in-force", "unstated", "every-firm", "every-firm-legacy"],
)
def test_the_frozen_cohort_of_the_legacy_section(
    legacy: bool | None, of_legacy: bool, kept: bool
) -> None:
    """The increments frozen in 1983 are of the general warehouses alone."""
    ccnl = load_ccnl(_SLUG)
    rules = ccnl.parameters.seniority_increments
    assert rules.frozen_cohort is not None
    assert rules.frozen_cohort.legacy_section is True
    frozen = rules.frozen_cohort.model_copy(update={"legacy_section": of_legacy})
    rules = rules.model_copy(update={"frozen_cohort": frozen})
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": rules})
    chosen = with_section_elements(
        ccnl.model_copy(update={"parameters": parameters}), legacy
    ).parameters.seniority_increments
    assert chosen.frozen_cohort == (frozen if kept else None)
    assert (chosen.in_service_cohort is None) is bool(legacy)
