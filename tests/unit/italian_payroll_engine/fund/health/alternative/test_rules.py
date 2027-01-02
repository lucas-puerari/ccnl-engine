"""Which fund owes the element of an unpaid fund (Unionchimica ENFEA)."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.alternative.rules import (
    element_holder,
    paid_codes,
    unstated,
)

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund

_FUNDS = {
    f.code: f
    for f in load_ccnl("chimica-affini-pmi-unionchimica").parameters.health_funds
}
_ENFEA, _RLS, _SALUTE = _FUNDS["enfea"], _FUNDS["enfea_rls"], _FUNDS["enfea_salute"]


def test_an_unpaid_holder_owes_its_own_element() -> None:
    """ENFEA not paid: its own element, whatever ENFEA Salute does."""
    funds = (_ENFEA, _SALUTE)
    assert element_holder(_ENFEA, funds, frozenset({"enfea_salute"})) is _ENFEA
    assert element_holder(_ENFEA, funds, frozenset()) is _ENFEA


def test_a_linked_fund_owes_the_element_of_its_paid_holder() -> None:
    """ENFEA Salute not paid, ENFEA paid: the 25 EUR of ENFEA."""
    assert element_holder(_SALUTE, (_ENFEA, _SALUTE), frozenset({"enfea"})) is _ENFEA


def test_the_holder_is_found_by_its_group() -> None:
    """ENFEA Salute names the group: the RLS way holds the element too."""
    assert element_holder(_SALUTE, (_RLS, _SALUTE), frozenset({"enfea_rls"})) is _RLS


def test_with_the_holder_unpaid_the_linked_fund_owes_nothing_of_its_own() -> None:
    """Neither paid: ENFEA Salute has no element, ENFEA posts the 25 EUR."""
    assert element_holder(_SALUTE, (_ENFEA, _SALUTE), frozenset()) is _SALUTE


def test_only_the_first_unpaid_linked_fund_owes_the_element() -> None:
    """Two funds standing for ENFEA, both unpaid: one element."""
    other = _SALUTE.model_copy(update={"code": "other"})
    funds: tuple[ContractualFund, ...] = (_ENFEA, _SALUTE, other)
    paid = frozenset({"enfea"})

    assert element_holder(_SALUTE, funds, paid) is _ENFEA
    assert element_holder(other, funds, paid) is None


def test_a_fund_without_a_link_is_never_held_by_an_ungrouped_fund() -> None:
    """No ``alternative_in``: a paid fund with no group does not match it."""
    ungrouped = _ENFEA.model_copy(update={"group": None})
    plain = _SALUTE.model_copy(update={"alternative_in": None})

    assert element_holder(plain, (ungrouped, plain), frozenset({"enfea"})) is plain


def test_a_paid_fund_without_an_element_holds_nothing() -> None:
    """A paid fund of the group with no element is not a holder."""
    bare = _ENFEA.model_copy(update={"alternative": None})

    assert element_holder(_SALUTE, (bare, _SALUTE), frozenset({"enfea"})) is _SALUTE


#: ENFEA as a fund paid by default, and the plain fund with nothing in its place.
_DEFAULT = _ENFEA.model_copy(update={"default_paid": True})
_PLAIN = _SALUTE.model_copy(update={"alternative_in": None, "code": "plain"})


@pytest.mark.parametrize(
    ("stated", "paid", "open_codes"),
    [
        (None, {"enfea", "plain"}, ["enfea_rls"]),
        (frozenset(), {"plain"}, []),
        (frozenset({"enfea_rls"}), {"enfea_rls", "plain"}, []),
    ],
    ids=["nothing-stated", "none-paid", "one-paid"],
)
def test_a_fund_paid_by_default_is_a_choice_once_the_funds_are_stated(
    stated: frozenset[str] | None, paid: set[str], open_codes: list[str]
) -> None:
    """Unstated, it is paid; stated without it, it is not."""
    funds = (_DEFAULT, _RLS, _PLAIN)

    assert paid_codes(funds, stated) == paid
    assert [f.code for f in unstated(funds, stated)] == open_codes
