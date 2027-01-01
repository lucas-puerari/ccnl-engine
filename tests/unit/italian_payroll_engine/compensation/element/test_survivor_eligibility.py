"""Stated earned steps cannot override contract eligibility or a level transition."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.employment.inputs import Apprentice, FixedTerm, Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SenioritySource,
)
from tests.unit.italian_payroll_engine.compensation.element.builders import (
    CHAIN_SENIORITY,
    CHAIN_WORKER,
)


def _stated(months: int = 23) -> SeniorityFact:
    return SeniorityFact(
        months,
        date(2025, 12, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(1, Decimal(77)),
    )


def test_apprentice_does_not_receive_stated_earned_steps() -> None:
    """Logistica 3S: 1970.37 x 75% = 1477.78; 77 retained + a new step pays zero."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("3S"),
        Apprentice(months_elapsed=5, track="standard"),
        date(2026, 1, 1),
        worker=CHAIN_WORKER,
        service=replace(CHAIN_SENIORITY, months=24, increment_months=0, fact=_stated()),
    )
    assert (
        chain.base,
        chain.seniority,
        tuple((a.code, v) for a, v in chain.allowances),
        chain.limitations,
    ) == (
        Decimal("1477.78"),
        Decimal(0),
        (
            ("EPA", Decimal(30)),
            ("EDR_2021", Decimal(10)),
            ("ELEMENTO_PEREQUATIVO", Decimal("30.01")),
            ("INDENNITA_TRASPORTI_SPECIALI", Decimal("193.10")),
        ),
        (),
    )
    assert scaling is not None
    assert scaling.percentage == Decimal("0.75")


def test_fixed_term_exclusion_blocks_stated_earned_steps() -> None:
    """Agricultural fixed term pays base 1330.25, not 77 + 11.36 = 88.36."""
    ccnl = load_ccnl("operai-agricoli-florovivaisti")
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("Area2"),
        FixedTerm(),
        date(2026, 1, 1),
        worker=CHAIN_WORKER,
        service=replace(CHAIN_SENIORITY, months=24, increment_months=0, fact=_stated()),
    )
    assert scaling is None
    assert (chain.base, chain.seniority, chain.allowances, chain.limitations) == (
        Decimal("1330.25"),
        Decimal(0),
        (),
        (),
    )


def test_transition_prices_new_step_at_promoted_level() -> None:
    """6J to 6: base 1625.41, retained 18.78 + 20.66 = 39.44; extras 215.61."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    fact = SeniorityFact(
        36,
        date(2026, 1, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(1, Decimal("18.78")),
    )
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("6J"),
        Permanent(),
        date(2026, 2, 1),
        worker=replace(CHAIN_WORKER, hired_on=date(2020, 1, 1)),
        service=replace(
            CHAIN_SENIORITY, months=48, fact=fact, level_started_on=date(2025, 1, 1)
        ),
    )
    assert scaling is None
    assert (
        chain.base,
        chain.seniority,
        tuple((a.code, v) for a, v in chain.allowances),
        chain.limitations,
    ) == (
        Decimal("1625.41"),
        Decimal("39.44"),
        (
            ("EPA", Decimal("23.33")),
            ("EDR_2021", Decimal("8.26")),
            ("ELEMENTO_PEREQUATIVO", Decimal("24.73")),
            ("INDENNITA_TRASPORTI_SPECIALI", Decimal("159.29")),
        ),
        (),
    )


def test_transition_before_cutoff_uses_stated_level_start() -> None:
    """November 2025: level 6 pays 1592.38 and 18.78 + 20.66 = 39.44.

    Without the 2024 level start, junior base 1464.53 and two 18.78
    steps = 37.56 would instead be paid.
    """
    ccnl = load_ccnl("logistica-trasporto-confetra")
    fact = SeniorityFact(
        36,
        date(2025, 10, 1),
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(1, Decimal("18.78")),
    )
    chain, scaling = _resolve_chain(
        ccnl,
        ccnl.level_by_code("6J"),
        Permanent(),
        date(2025, 11, 1),
        worker=replace(CHAIN_WORKER, hired_on=date(2020, 1, 1)),
        service=replace(
            CHAIN_SENIORITY,
            months=48,
            increment_months=0,
            fact=fact,
            level_started_on=date(2024, 1, 1),
        ),
    )
    assert scaling is None
    assert (
        chain.base,
        chain.seniority,
        tuple((a.code, v) for a, v in chain.allowances),
        chain.limitations,
    ) == (
        Decimal("1592.38"),
        Decimal("39.44"),
        (
            ("EPA", Decimal("23.33")),
            ("EDR_2021", Decimal("8.26")),
            ("ELEMENTO_PEREQUATIVO", Decimal("24.24")),
            ("INDENNITA_TRASPORTI_SPECIALI", Decimal("156.05")),
        ),
        (),
    )


def test_apprentice_promotion_requires_preserved_seniority() -> None:
    """At month 25, junior 6J moves to 6: an old step is 18.78, not 20.66."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    with pytest.raises(InvalidInputError, match="prior-level increments") as caught:
        _resolve_chain(
            ccnl,
            ccnl.level_by_code("6J"),
            Apprentice(25, track="standard"),
            date(2025, 11, 1),
            worker=CHAIN_WORKER,
            service=replace(CHAIN_SENIORITY, months=24),
        )
    assert caught.value.field == "Employment.seniority"
    assert caught.value.feature == "seniority"


def test_transition_requires_preserved_seniority_before_chain() -> None:
    """A mature 6J step is 18.78, not the new level-6 step 20.66."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    with pytest.raises(InvalidInputError, match="prior-level increments") as caught:
        _resolve_chain(
            ccnl,
            ccnl.level_by_code("6J"),
            Permanent(),
            date(2026, 1, 1),
            worker=replace(CHAIN_WORKER, hired_on=date(2020, 1, 1)),
            service=replace(
                CHAIN_SENIORITY, months=48, level_started_on=date(2025, 1, 1)
            ),
        )
    assert caught.value.feature == "seniority"
