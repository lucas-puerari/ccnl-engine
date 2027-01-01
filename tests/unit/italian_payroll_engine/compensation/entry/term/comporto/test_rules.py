"""The sick days of a placed fixed term take the place of those of the CCNL."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.term.comporto.rules import (
    with_term_comporto,
)
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

_CCNL = load_ccnl("comunicazione-artigianato-confartigianato")
_YEAR = FixedTerm(planned_months=12, entry_pay=True)
_LONGER = FixedTerm(planned_months=13, entry_pay=True)


def test_the_days_over_the_episodes() -> None:
    """Impiegati: the cap of the cumulation, 210 days for a disabled worker."""
    work = with_term_comporto(_CCNL, _YEAR).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    cumulation = work.sickness_rules.cumulation
    assert cumulation is not None

    assert cumulation.fixed_term_comporto_days == 120
    share = cumulation.disabled_comporto_increase
    assert share is not None
    assert round(120 * share, 2) == Decimal("89.75")


def test_the_days_of_a_window() -> None:
    """Operai: one illness or the sum of them in the 24 months."""
    ccnl = with_sickness_variant(_CCNL, WorkerCategory.OPERAIO, _LONGER)
    work = with_term_comporto(ccnl, _LONGER).work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None

    assert rules.max_duration_days == 150
    assert rules.disabled_comporto_days == 240
    assert [(w.comporto_days, w.window_months) for w in rules.comporto_windows] == [
        (150, 24)
    ]


def test_a_rule_that_adds_nothing_for_a_disability() -> None:
    """Without days more of the CCNL there are none here."""
    ccnl = with_sickness_variant(_CCNL, WorkerCategory.OPERAIO, _YEAR)
    work = ccnl.work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert _CCNL.work_rules is not None
    general = _CCNL.work_rules.sickness_rules
    assert general is not None
    assert general.cumulation is not None
    cumulation = general.cumulation.model_copy(
        update={"disabled_comporto_increase": None}
    )
    window = work.sickness_rules.model_copy(update={"disabled_comporto_days": None})
    summed = general.model_copy(update={"cumulation": cumulation})

    for rules in (window, summed):
        plain = work.model_copy(update={"sickness_rules": rules})
        found = with_term_comporto(
            _CCNL.model_copy(update={"work_rules": plain}), _YEAR
        ).work_rules
        assert found is not None
        held = found.sickness_rules
        assert held is not None
        assert held.disabled_comporto_days is None
        assert held.cumulation is None or (
            held.cumulation.disabled_comporto_increase is None
            and held.cumulation.fixed_term_comporto_days == 120
        )


def test_the_contracts_that_keep_the_rules_of_the_ccnl() -> None:
    """Another contract, a CCNL without the clause, its days or a sickness rule."""
    rule = _CCNL.fixed_term_entry_pay
    assert rule is not None
    assert _CCNL.work_rules is not None
    silent = _CCNL.work_rules.model_copy(update={"sickness_rules": None})
    others = [
        _CCNL.model_copy(update={"fixed_term_entry_pay": None}),
        _CCNL.model_copy(
            update={"fixed_term_entry_pay": rule.model_copy(update={"comporto": ()})}
        ),
        _CCNL.model_copy(update={"work_rules": None}),
        _CCNL.model_copy(update={"work_rules": silent}),
    ]

    assert with_term_comporto(_CCNL, FixedTerm(planned_months=12)) is _CCNL
    assert with_term_comporto(_CCNL, Permanent()) is _CCNL
    for ccnl in others:
        assert with_term_comporto(ccnl, _YEAR) is ccnl
