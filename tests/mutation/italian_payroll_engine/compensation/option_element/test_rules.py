"""The elements an employer option keeps or removes, and their issues."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.indemnity.rules import (
    indemnity_allowances,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.option_element.rules import (
    with_option_elements,
)
from italian_payroll_engine.compensation.option_element.validators import (
    option_element_issues,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.option.models import (
    INTEGRATIVE,
    INTEGRATIVE_AGREEMENT,
    INTEGRATIVE_LEAVE,
    INTEGRATIVE_NO_AGREEMENT,
    KNOWN_OPTIONS,
)
from tests.unit.italian_payroll_engine.builders import _series

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_SLUG = "autoferrotranvieri-internavigatori"
_DAY = date(2026, 3, 1)
_FULL, _HALF = "TRATT_INTEGRATIVO", "TRATT_INTEGRATIVO_50"


def _codes(ccnl: CCNL, level: str) -> set[str]:
    return {a.code for a in ccnl.level_by_code(level).fixed_allowances}


def _without_default(ccnl: CCNL) -> CCNL:
    option = ccnl.parameters.employer_options[INTEGRATIVE]
    options = {INTEGRATIVE: option.model_copy(update={"default": None})}
    parameters = ccnl.parameters.model_copy(update={"employer_options": options})
    return ccnl.model_copy(update={"parameters": parameters})


def test_the_engine_knows_the_three_choices() -> None:
    """Agreement, no agreement and the days off in its place."""
    assert KNOWN_OPTIONS[INTEGRATIVE] == frozenset({
        INTEGRATIVE_AGREEMENT,
        INTEGRATIVE_NO_AGREEMENT,
        INTEGRATIVE_LEAVE,
    })


def test_a_ccnl_without_option_elements_is_unchanged() -> None:
    """The same CCNL object comes back and nothing is reported."""
    ccnl = load_ccnl("metalmeccanico-federmeccanica")

    filtered, unstated = with_option_elements(ccnl, "C3", {}, _DAY)

    assert filtered is ccnl
    assert unstated == ()


def test_the_default_keeps_its_element_and_reports_the_level() -> None:
    """No choice stated: no_agreement keeps the 20, drops the 40, reports both."""
    ccnl = load_ccnl(_SLUG)

    filtered, unstated = with_option_elements(ccnl, "100", {}, _DAY)

    assert unstated == ((INTEGRATIVE, _FULL), (INTEGRATIVE, _HALF))
    for level in ("100", "250"):
        assert _HALF in _codes(filtered, level)
        assert _FULL not in _codes(filtered, level)
        assert "EDR_2024" in _codes(filtered, level)


def test_a_stated_choice_is_not_reported() -> None:
    """company_agreement keeps the 40 and drops the 20, with no report."""
    ccnl = load_ccnl(_SLUG)

    filtered, unstated = with_option_elements(
        ccnl, "100", {INTEGRATIVE: INTEGRATIVE_AGREEMENT}, _DAY
    )

    assert unstated == ()
    assert _FULL in _codes(filtered, "100")
    assert _HALF not in _codes(filtered, "100")


def test_elements_in_a_not_applicable_gap_are_not_reported() -> None:
    """An element not applicable on the day leaves no report."""
    ccnl = load_ccnl(_SLUG)
    gap = TimeSeries.model_validate({
        "periods": [
            {
                "valid_from": "2024-01-01",
                "valid_until": None,
                "gap_kind": "not_applicable",
            }
        ]
    })
    levels = tuple(
        lv.model_copy(
            update={
                "fixed_allowances": tuple(
                    a.model_copy(update={"monthly": gap}) if a.option else a
                    for a in lv.fixed_allowances
                )
            }
        )
        for lv in ccnl.levels
    )

    _, unstated = with_option_elements(
        ccnl.model_copy(update={"levels": levels}), "100", {}, _DAY
    )

    assert unstated == ()


def test_an_unknown_level_reports_nothing() -> None:
    """Only the elements of the run's level are reported."""
    _, unstated = with_option_elements(load_ccnl(_SLUG), "999", {}, _DAY)

    assert unstated == ()


def test_an_option_without_default_pays_none() -> None:
    """Without a default and a stated choice, neither element is paid."""
    ccnl = _without_default(load_ccnl(_SLUG))

    filtered, unstated = with_option_elements(ccnl, "100", {}, _DAY)

    assert not {_FULL, _HALF} & _codes(filtered, "100")
    assert len(unstated) == 2


def _ctx(ccnl: CCNL, unstated: tuple[tuple[str, str], ...]) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(contract=SimpleNamespace(ccnl=ccnl, option_unstated=unstated)),
    )


def test_no_unstated_element_gives_no_issue() -> None:
    """Nothing left to a default: no issue."""
    assert option_element_issues(_ctx(load_ccnl(_SLUG), ())) == ()


def test_a_default_gives_a_non_blocking_notice() -> None:
    """A default the CCNL gives: a provisional notice that does not block."""
    ctx = _ctx(load_ccnl(_SLUG), ((INTEGRATIVE, _FULL), (INTEGRATIVE, _HALF)))

    (issue,) = option_element_issues(ctx)

    assert issue.code == "option_integrative_treatment_unstated"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.fact == "options"
    assert issue.capability == "base_salary"
    assert f"{_FULL}, {_HALF}" in issue.message
    assert "'no_agreement'" in issue.message
    assert "no_agreement, company_agreement, paid_leave" in issue.message


def test_no_default_gives_the_missing_fact() -> None:
    """No default: the incomplete missing-fact issue of the option."""
    ctx = _ctx(_without_default(load_ccnl(_SLUG)), ((INTEGRATIVE, _HALF),))

    (issue,) = option_element_issues(ctx)

    assert issue.code == "option_integrative_treatment_unknown"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert f"{_HALF} not paid" in issue.message


def test_an_undeclared_option_gives_the_missing_fact_per_option() -> None:
    """One issue per option, sorted, its elements joined."""
    ctx = _ctx(load_ccnl(_SLUG), (("zeta", "Z"), ("alpha", "A1"), ("alpha", "A2")))

    issues = option_element_issues(ctx)

    assert [i.code for i in issues] == ["option_alpha_unknown", "option_zeta_unknown"]
    assert "A1, A2 not paid" in issues[0].message


def _allowance(code: str, **flags: object) -> Allowance:
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": _series("10.00"),
        **flags,
    })


def test_an_option_needs_its_choices_and_back() -> None:
    """An option without choices, or choices without an option, raise."""
    with pytest.raises(ValidationError, match="go together"):
        _allowance("A", option=INTEGRATIVE)
    with pytest.raises(ValidationError, match="go together"):
        _allowance("A", option_choices=(INTEGRATIVE_AGREEMENT,))


def test_the_indemnities_leave_out_the_allowances_not_relevant() -> None:
    """Not relevant and in kind are left out, but in kind in the global pay stays.

    10.004 + 2.003 + 7.00 = 19.007, rounded to 19.01.
    """
    chain = MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(20),
        allowances=(
            (_allowance("A"), Decimal("10.004")),
            (_allowance("B", indemnity_relevant=False), Decimal(40)),
            (_allowance("C", in_kind=True), Decimal(5)),
            (_allowance("D"), Decimal("2.003")),
            (_allowance("E", in_kind=True, in_global_pay=True), Decimal(7)),
            (
                _allowance(
                    "F", in_kind=True, in_global_pay=True, indemnity_relevant=False
                ),
                Decimal(3),
            ),
        ),
    )

    assert indemnity_allowances(chain) == Decimal("19.01")
    assert chain.allowances_total == Decimal("52.01")


def test_a_level_without_option_elements_is_kept_as_is() -> None:
    """Only the levels that lose an element are copied."""
    ccnl = load_ccnl(_SLUG)
    bare = ccnl.level_by_code("100")
    bare = bare.model_copy(
        update={
            "fixed_allowances": tuple(a for a in bare.fixed_allowances if not a.option)
        }
    )
    levels = tuple(bare if lv.code == "100" else lv for lv in ccnl.levels)

    filtered, _ = with_option_elements(
        ccnl.model_copy(update={"levels": levels}), "100", {}, _DAY
    )

    assert filtered.level_by_code("100") is bare
    assert filtered.level_by_code("250") is not ccnl.level_by_code("250")
