"""Entry salary preflight, transitions and structured input errors."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import TransitionHireBand
from italian_payroll_engine.compensation.entry.service.rules import Absences
from italian_payroll_engine.compensation.entry.step.rules import category_step
from italian_payroll_engine.compensation.entry.transition.rules import (
    _repriced_at_once,
    require_effective_salary,
    transitioned_level,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

_LOGISTICS = "logistica-trasporto-confetra"
_CRAFTS = "metalmeccanico-artigianato"
_PORTERS = "portieri-fabbricati-confedilizia"
_PHARMACY = "farmacie-private-h121"


@pytest.mark.parametrize(
    ("hire", "apprentice", "agreement", "code", "field", "told"),
    [
        (
            None,
            True,
            _LOGISTICS,
            "6J",
            "Employment.level_code",
            "entry-level apprenticeship requires its own progression",
        ),
        (
            None,
            False,
            _LOGISTICS,
            "6J",
            "Employment.employment_period",
            "hire date is required to select the junior transition cohort",
        ),
        (
            date(2017, 12, 31),
            False,
            _LOGISTICS,
            "6J",
            "Employment.level_started_on",
            (
                "the clause that moves workers up from level 6J does not cover a hire "
                "before its first cohort: state the level they hold"
            ),
        ),
        (
            None,
            False,
            _PORTERS,
            "C4_PRIMO_IMPIEGO",
            "Employment.employment_period",
            "hire date is required to count the months of effective service",
        ),
    ],
)
def test_transition_errors_identify_the_fact_to_correct(
    hire: date | None,
    apprentice: bool,
    agreement: str,
    code: str,
    field: str,
    told: str,
) -> None:
    """The caller can route each blocking error to its own input field."""
    ccnl = load_ccnl(agreement)
    level = ccnl.level_by_code(code)
    if apprentice:
        level = level.model_copy(update={"transition_apprentice_months": None})
    with pytest.raises(InvalidInputError) as caught:
        transitioned_level(
            ccnl,
            level,
            Apprentice(6) if apprentice else Permanent(),
            date(2025, 7, 1),
            date(2024, 1, 1),
            hired_on=hire,
            absent=Absences(),
        )
    assert (caught.value.field, caught.value.feature) == (field, "base_salary")
    assert str(caught.value) == told


@pytest.mark.parametrize(
    ("hire", "code"),
    [
        (None, "1"),
        (date(2023, 8, 1), "1"),
        (date(2023, 7, 31), "Q3"),
    ],
    ids=["unstated", "next-month", "month-of-the-end"],
)
def test_a_level_that_pays_without_the_hire_date(hire: date | None, code: str) -> None:
    """Farmacie art. 3, level 1: Q3 after 24 months, level 1 without the date."""
    ccnl = load_ccnl(_PHARMACY)
    level = ccnl.level_by_code("1")
    found = transitioned_level(
        ccnl,
        level,
        Permanent(),
        date(2025, 7, 1),
        None,
        hired_on=hire,
        absent=Absences(),
    )
    assert found.code == code


@pytest.mark.parametrize(
    ("at_next", "fixed", "expected"),
    [(False, False, True), (True, False, False), (False, True, False)],
)
def test_only_immediate_repricing_waives_preservation(
    at_next: bool, fixed: bool, expected: bool
) -> None:
    """Deferred, fixed and immediate rules have distinct consequences."""
    ccnl = load_ccnl(_CRAFTS)
    increments = ccnl.parameters.seniority_increments
    rule = increments.on_promotion
    assert rule is not None
    rule = rule.model_copy(update={"at_next_increment": at_next, "kept_fixed": fixed})
    increments = increments.model_copy(update={"on_promotion": rule})
    parameters = ccnl.parameters.model_copy(update={"seniority_increments": increments})
    assert (
        _repriced_at_once(ccnl.model_copy(update={"parameters": parameters}))
        is expected
    )


@pytest.mark.parametrize(
    ("hire", "start", "code", "expected"),
    [
        (date(2024, 11, 16), None, "6", "5"),
        (date(2024, 11, 16), date(2025, 1, 1), "6", "6"),
        (None, None, "6", "6"),
        (date(2024, 11, 16), None, "5", "5"),
    ],
)
def test_only_chain_entries_can_infer_the_level_start(
    hire: date | None, start: date | None, code: str, expected: str
) -> None:
    """Twelve months end 16 November; a stated January start has ten months."""
    contract = Permanent()
    ccnl = category_step(load_ccnl(_CRAFTS), WorkerCategory.IMPIEGATO, contract)
    level = ccnl.level_by_code(code)
    assert (
        transitioned_level(
            ccnl, level, contract, date(2025, 11, 1), start, hired_on=hire
        ).code
        == expected
    )


def test_chain_passes_the_hire_date_to_the_next_cohort() -> None:
    """Six months from January reach L116; nine more reach L119 in April."""
    ccnl = load_ccnl(f"{_LOGISTICS}-viaggiante")
    intermediate = ccnl.level_by_code("L116").model_copy(
        update={
            "transition_hire_bands": (
                TransitionHireBand(hired_from=date(2026, 1, 1), after_months=9),
            )
        }
    )
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                intermediate if level.code == "L116" else level for level in ccnl.levels
            )
        }
    )
    hire = date(2026, 1, 1)
    assert (
        transitioned_level(
            ccnl,
            ccnl.level_by_code("L110"),
            Permanent(),
            date(2027, 4, 1),
            hire,
            hired_on=hire,
        ).code
        == "L119"
    )


def test_salary_preflight_preserves_apprentice_and_cohort_facts() -> None:
    """At 18 months the cohort pays 1592.38; a six-month apprentice stays at 1464.53."""
    ccnl = load_ccnl(_LOGISTICS)
    junior = ccnl.level_by_code("6J")
    month, start, hire = date(2025, 7, 1), date(2024, 1, 1), date(2019, 1, 1)
    earned_months = SeniorityFact(24, month, SenioritySource.PAYSLIP)
    apprentice = require_effective_salary(
        ccnl, junior, Apprentice(6), month, start, hire, earned_months
    )
    regular = require_effective_salary(ccnl, junior, Permanent(), month, start, hire)
    assert apprentice.base_salary.value_at(month) == Decimal("1464.53")
    assert regular.base_salary.value_at(month) == Decimal("1592.38")
    with pytest.raises(InvalidInputError) as caught:
        require_effective_salary(
            ccnl, junior, Permanent(), month, start, hire, earned_months
        )
    assert caught.value.field == "Employment.seniority"


def test_salary_preflight_scopes_a_salary_gap() -> None:
    """A missing table is reported with the agreement, feature and date."""
    ccnl = load_ccnl(_LOGISTICS)
    level = ccnl.level_by_code("6")
    day = date(1900, 1, 1)
    with pytest.raises(MissingRuleError) as caught:
        require_effective_salary(ccnl, level, Permanent(), day, None)
    assert (caught.value.ruleset, caught.value.feature, caught.value.as_of) == (
        _LOGISTICS,
        "base_salary",
        day,
    )


@pytest.mark.parametrize(
    ("absence", "expected"),
    [
        (Absences(), Decimal("1512.61")),
        (Absences(frozenset({date(2026, 5, 1)})), Decimal("1290.52")),
    ],
)
def test_service_transition_uses_absences_in_both_salary_checks(
    absence: Absences, expected: Decimal
) -> None:
    """Twelve months end 31 July, or 1 August with one day out of service."""
    ccnl = load_ccnl(_PORTERS)
    level = ccnl.level_by_code("C4_PRIMO_IMPIEGO")
    month, hire = date(2026, 7, 1), date(2025, 7, 31)
    seniority = SeniorityFact(24, month, SenioritySource.PAYSLIP)
    paid = require_effective_salary(
        ccnl, level, Permanent(), month, None, hire, absent=absence
    )
    assert paid.base_salary.value_at(month) == expected
    if paid is level:
        require_effective_salary(
            ccnl, level, Permanent(), month, None, hire, seniority, absence
        )
    else:
        with pytest.raises(InvalidInputError) as caught:
            require_effective_salary(
                ccnl, level, Permanent(), month, None, hire, seniority, absence
            )
        assert (caught.value.field, caught.value.feature) == (
            "Employment.seniority",
            "seniority",
        )
