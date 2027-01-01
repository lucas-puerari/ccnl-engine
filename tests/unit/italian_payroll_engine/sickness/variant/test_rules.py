"""Sick-leave rules of a worker category or of apprentices.

Tabacco art. 34 pays the impiegati and quadri by seniority over 12 months
of comporto, the operai 100% for 180 days; Federalimentare art. 21 pays
the apprentice the normal pay for at most six months a year.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_TABACCO = load_ccnl("tabacco-apti")
_ALIMENTARI = load_ccnl("alimentari-federalimentare")


def _rules(ccnl: CCNL) -> SicknessRules:
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.sickness_rules
    assert rules is not None
    return rules


def test_two_matching_sickness_roles_are_invalid() -> None:
    """Two applicable role rules cannot be selected alphabetically."""
    ccnl = load_ccnl("tessile-smi")
    work = ccnl.work_rules
    assert work is not None
    role, clause = next(iter(work.sickness_rules_by_role.items()))
    varied = ccnl.model_copy(
        update={
            "work_rules": work.model_copy(
                update={
                    "sickness_rules_by_role": {role: clause, "another_role": clause}
                }
            )
        }
    )
    with pytest.raises(InvalidInputError) as raised:
        with_sickness_variant(
            varied,
            WorkerCategory.OPERAIO,
            Permanent(),
            roles=frozenset({role, "another_role"}),
        )
    assert raised.value.field == "Employment.roles"
    assert raised.value.feature == "sickness"


def test_tabacco_operai_keep_the_general_rule() -> None:
    """Operai: 100% for 180 days, no cumulation."""
    rules = _rules(with_sickness_variant(_TABACCO, WorkerCategory.OPERAIO, None))
    assert rules.max_duration_days == 180
    assert rules.cumulation is None


@pytest.mark.census("tabacco-apti")
def test_tabacco_impiegati_and_quadri_take_the_twelve_months() -> None:
    """4+4, 5+5, 6+6 months over 365 days of comporto, counted over the chain."""
    for category in (WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO):
        cumulation = _rules(
            with_sickness_variant(_TABACCO, category, Permanent())
        ).cumulation
        assert cumulation is not None
        assert cumulation.comporto_over_chain
        assert cumulation.reset_after_days == 365
        assert [
            (b.seniority_months_from, b.full_pay_days, b.comporto_days)
            for b in cumulation.bands
        ] == [
            (0, 120, 365),
            (60, 150, 365),
            (120, 180, 365),
        ]
        assert [b.step_rate(2 * b.full_pay_days) for b in cumulation.bands] == [
            Decimal("0.5")
        ] * 3
        assert [b.step_rate(2 * b.full_pay_days + 1) for b in cumulation.bands] == [
            None
        ] * 3


def test_without_a_category_the_general_rule_holds() -> None:
    """No category, no variant."""
    assert with_sickness_variant(_TABACCO, None, None) is _TABACCO


def test_an_alimentari_apprentice_takes_six_months_a_year() -> None:
    """Art. 21: 100% of the gross pay, 180 days in the calendar year."""
    rules = _rules(
        with_sickness_variant(
            _ALIMENTARI, WorkerCategory.OPERAIO, Apprentice(months_elapsed=6)
        )
    )
    assert rules.carenza_integration_rate == rules.full_pay_integration_rate == 1
    assert not rules.net_basis
    assert rules.comporto_calendar_year
    assert rules.max_duration_days == 180


def test_an_alimentari_employee_keeps_the_general_rule() -> None:
    """Not an apprentice and no category rule: the CCNL is unchanged."""
    assert (
        with_sickness_variant(_ALIMENTARI, WorkerCategory.OPERAIO, None) is _ALIMENTARI
    )


def test_a_ccnl_without_work_rules_is_unchanged() -> None:
    """Nothing to vary."""
    bare = _TABACCO.model_copy(update={"work_rules": None})
    assert (
        with_sickness_variant(
            bare, WorkerCategory.IMPIEGATO, Apprentice(months_elapsed=1)
        )
        is bare
    )


def test_a_fixed_term_impiegato_keeps_the_general_rule() -> None:
    """Art. 34: the 12 months are of the impiegato 'a tempo indeterminato'."""
    fixed = FixedTerm()
    rules = _rules(with_sickness_variant(_TABACCO, WorkerCategory.IMPIEGATO, fixed))
    assert rules.cumulation is None
    assert rules.max_duration_days == 180


def test_a_permanent_impiegato_takes_the_twelve_months() -> None:
    """The same worker on a permanent contract."""
    rules = _rules(
        with_sickness_variant(_TABACCO, WorkerCategory.IMPIEGATO, Permanent())
    )
    assert rules.cumulation is not None


@pytest.mark.census("tabacco-apti")
def test_a_tabacco_apprentice_takes_full_pay_six_months_a_year() -> None:
    """Art. 6 as renewed in 2025: 100% of the normal pay, 6 months a year."""
    apprentice = Apprentice(months_elapsed=3)
    rules = _rules(
        with_sickness_variant(_TABACCO, WorkerCategory.IMPIEGATO, apprentice)
    )
    assert (
        rules.carenza_integration_rate == rules.full_pay_integration_rate == Decimal(1)
    )
    assert rules.comporto_calendar_year
    assert rules.max_duration_days == 180


@pytest.mark.parametrize(
    "slug",
    ["commercio-confcommercio", "terziario-confesercenti", "dmo-federdistribuzione"],
)
def test_a_terziario_apprentice_takes_the_sixty_percent(slug: str) -> None:
    """Art. 54 (DMO art. 47): 60% gross carenza for six events, 60% in hospital."""
    rules = _rules(
        with_sickness_variant(
            load_ccnl(slug), WorkerCategory.IMPIEGATO, Apprentice(months_elapsed=6)
        )
    )
    events = rules.carenza_by_event
    assert events is not None
    assert (events.from_event, events.rates, events.exemptions) == (
        7,
        (Decimal(0),),
        False,
    )
    assert rules.carenza_integration_rate == rules.hospital_employer_share
    assert rules.carenza_integration_rate == Decimal("0.6")
    assert rules.full_pay_integration_rate == 0
    assert rules.after_probation
    assert not rules.net_basis
    assert not rules.apprentices_excluded
    assert [w.window_days for w in rules.comporto_windows] == [365]
    assert rules.comporto_calendar_year is not bool(rules.comporto_windows)
    assert rules.max_duration_days == 180


_COMMERCIO = load_ccnl("commercio-confcommercio")


@pytest.mark.parametrize(
    ("level", "contract", "months_from"),
    [
        ("OV1", Permanent(), [0, 72]),
        ("OV2", Permanent(), [0, 72]),
        ("4", Permanent(), None),
        ("OV1", Apprentice(months_elapsed=3), [0, 72]),
        ("4", Apprentice(months_elapsed=3), None),
    ],
)
def test_the_rules_of_a_level(
    level: str, contract: object, months_from: list[int] | None
) -> None:
    """Commercio's operatori di vendita take their own rules.

    So do their apprentices (annex 3 on the apprenticeship, point 2); level
    4 keeps the general rule and its apprentice the apprentice's.
    """
    rules = _rules(
        with_sickness_variant(_COMMERCIO, WorkerCategory.IMPIEGATO, contract, level)
    )
    cumulation = rules.cumulation

    assert (
        None
        if cumulation is None
        else [b.seniority_months_from for b in cumulation.bands]
    ) == months_from


_COMMERCIO = load_ccnl("commercio-confcommercio")


def _injury_rate(ccnl: CCNL) -> Decimal | None:
    assert ccnl.work_rules is not None
    insured = ccnl.work_rules.insured_absence
    assert insured is not None
    assert insured.injury is not None
    return insured.injury.carenza_rate


@pytest.mark.parametrize(
    ("level", "carenza"), [("OV1", Decimal(1)), ("4", Decimal("0.60")), (None, None)]
)
def test_a_level_with_injury_rules_takes_them(
    level: str | None, carenza: Decimal | None
) -> None:
    """Commercio OV1 takes the art. 12 injury, level 4 keeps art. 193."""
    ccnl = with_sickness_variant(
        _COMMERCIO, WorkerCategory.IMPIEGATO, Permanent(), level
    )
    expected = Decimal("0.60") if carenza is None else carenza
    assert _injury_rate(ccnl) == expected


def test_injury_rules_by_level_need_the_insured_absence() -> None:
    """With no insured-absence rules there is no injury to replace."""
    work = _COMMERCIO.work_rules
    assert work is not None
    bare = _COMMERCIO.model_copy(
        update={"work_rules": work.model_copy(update={"insured_absence": None})}
    )
    ccnl = with_sickness_variant(bare, WorkerCategory.IMPIEGATO, Permanent(), "OV1")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.insured_absence is None


_METAL_CRAFTS = load_ccnl("metalmeccanico-artigianato")


@pytest.mark.parametrize(
    ("category", "net_basis"),
    [
        (WorkerCategory.OPERAIO, True),
        (WorkerCategory.IMPIEGATO, False),
        (WorkerCategory.QUADRO, False),
        (None, True),
    ],
)
def test_a_category_with_injury_rules_takes_them(
    category: WorkerCategory | None, net_basis: bool
) -> None:
    """The impiegati take art. 65, on the gross pay; the others art. 58."""
    ccnl = with_sickness_variant(_METAL_CRAFTS, category, Permanent(), "4")
    assert ccnl.work_rules is not None
    insured = ccnl.work_rules.insured_absence
    assert insured is not None
    assert insured.injury is not None
    assert insured.injury.net_basis is net_basis


def test_the_injury_rules_of_the_level_come_before_those_of_the_category() -> None:
    """With both, OV1 keeps the injury rules of its level, paid in full."""
    work = _COMMERCIO.work_rules
    assert work is not None
    assert work.insured_absence is not None
    general = {WorkerCategory.IMPIEGATO: work.insured_absence.injury}
    both = _COMMERCIO.model_copy(
        update={
            "work_rules": work.model_copy(update={"injury_rules_by_category": general})
        }
    )
    ccnl = with_sickness_variant(both, WorkerCategory.IMPIEGATO, Permanent(), "OV1")
    assert _injury_rate(ccnl) == Decimal(1)


def test_apprentice_injury_rule_precedes_the_category() -> None:
    """The apprentice gets the separate clause, not the manual advance."""
    ccnl = load_ccnl("carta-cartone-assocarta")
    original = ccnl.work_rules
    assert original is not None
    varied = with_sickness_variant(ccnl, WorkerCategory.OPERAIO, Apprentice(0), "C1")
    assert varied.work_rules is not None
    insured = varied.work_rules.insured_absence
    assert insured is not None
    assert insured.injury is original.apprentice_injury_rules
    assert insured.injury is not None
    assert not insured.injury.advanced
