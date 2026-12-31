"""The sickness of a fixed-term contract in proportion to its length.

Federmeccanica Titolo I art. 4: 122, 183 and 274 days over 24 months, for
contracts up to 24.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )


def _cumulation(slug: str = "metalmeccanico-federmeccanica") -> SicknessCumulation:
    work = load_ccnl(slug).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    assert work.sickness_rules.cumulation is not None
    return work.sickness_rules.cumulation


@pytest.mark.parametrize(
    ("months", "full", "comporto", "prolonged"),
    [
        pytest.param(1, 6, 8, 12, id="one"),
        pytest.param(6, 31, 46, 69, id="six"),
        pytest.param(12, 61, 92, 137, id="twelve-no-fraction"),
        pytest.param(24, 122, 183, 274, id="the-longest"),
    ],
)
def test_the_days_of_a_contract(
    months: int, full: int, comporto: int, prolonged: int
) -> None:
    """12 months: 122 / 2 = 61, 183 / 2 = 91.5, 274 / 2 = 137."""
    own = _cumulation().in_proportion(months)
    assert [(b.full_pay_days, b.comporto_days) for b in own.bands] == [(full, comporto)]
    assert own.prolonged is not None
    assert [b.comporto_days for b in own.prolonged.bands] == [prolonged]


@pytest.mark.parametrize("months", [None, 25], ids=["unknown", "longer"])
def test_the_other_contracts_keep_the_periods(months: int | None) -> None:
    """No length, or one past 24 months."""
    cumulation = _cumulation()
    assert cumulation.in_proportion(months) is cumulation


def test_a_ccnl_without_the_clause_is_not_scaled() -> None:
    """Confapi has none in its bundle."""
    cumulation = _cumulation("metalmeccanico-confapi")
    assert cumulation.in_proportion(6) is cumulation
    assert not cumulation.scales_term
    assert _cumulation().scales_term


def test_no_comporto_prolungato_stays_none() -> None:
    """The bands alone are scaled."""
    own = _cumulation().model_copy(update={"prolonged": None}).in_proportion(6)
    assert own.prolonged is None
    assert own.bands[0].full_pay_days == 31


def test_a_clause_without_a_scale_is_paid_whole() -> None:
    """Logistica art. 55 c. 15: settled, and the periods stay as they are."""
    cumulation = _cumulation("logistica-trasporto-confetra")
    assert cumulation.scales_term
    assert cumulation.in_proportion(6) is cumulation
    bare = cumulation.model_copy(update={"fixed_term_whole": None})
    assert not bare.scales_term
