"""A quadro stated by the category is paid the function allowance of his CCNL.

The clause gives it to who has the "qualifica di quadro" (L. 190/1985), which
the category of the employment states: the amounts are those of each text.

Unionmeccanica Confapi art. 98 (CCNL of 3 July 2017, p. 182): 69.72 to the
quadri of livello A, 49.06 to those of livello B, and "ai Quadri livello B
inquadrati nel punto d) parte IV delle Premesse (settore oreficeria) verrà
riconosciuta la somma di euro 32,75".
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import list_contracts, load_ccnl
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from italian_payroll_engine.pay_item.models import FixedAllowanceEarning
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.legal_scenario


def _quadri_allowances(
    ccnl_id: str, level: str, roles: frozenset[str] | None
) -> list[Decimal]:
    result = regular_period(
        month=5,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level,
            category=WorkerCategory.QUADRO,
            contract_type=Permanent(),
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=roles,
        ),
    )
    codes = {
        a.code
        for a in load_ccnl(ccnl_id).level_by_code(level).fixed_allowances
        if (a.role or "").startswith("quadro")
    }
    return [
        i.amount
        for i in result.pay_items
        if isinstance(i, FixedAllowanceEarning) and i.allowance_code in codes
    ]


@pytest.mark.parametrize("roles", [None, frozenset()], ids=["unstated", "empty"])
@pytest.mark.parametrize(
    ("ccnl_id", "level", "amount"),
    [
        ("alimentari-federalimentare", "1S", "100.00"),
        ("alimentaristi-cooperative-e016", "1A", "120.00"),
        ("alimentaristi-cooperative-e016", "1", "90.00"),
        ("calzaturiero-assocalzaturifici", "8", "41.31"),
        ("cemento-calce-gesso-industria", "AD3", "41.32"),
        ("cooperative-sociali", "E2", "77.47"),
        ("cooperative-sociali", "F1", "154.94"),
        ("cooperative-sociali", "F2", "232.41"),
        ("edilizia-ance-impiegati", "7", "140.00"),
        ("edilizia-pmi-confapi-aniem", "7", "140.00"),
        ("funivie-anef", "1S", "118.79"),
        ("funivie-anef", "1", "118.79"),
        ("metalmeccanico-confapi", "8", "49.06"),
        ("metalmeccanico-confapi", "9", "69.72"),
    ],
)
def test_the_category_alone_pays_the_function_allowance(
    ccnl_id: str, level: str, amount: str, roles: frozenset[str] | None
) -> None:
    """The caller states the qualification once."""
    assert _quadri_allowances(ccnl_id, level, roles) == [Decimal(amount)]


def test_a_quadro_of_the_oreficeria_has_its_own_amount_alone() -> None:
    """Confapi level 8: 32.75 and not 49.06 beside it."""
    roles = frozenset({"quadro_oreficeria"})

    assert _quadri_allowances("metalmeccanico-confapi", "8", roles) == [
        Decimal("32.75")
    ]


def _roles_asked(data: object, key: str = "") -> Iterator[str]:
    if isinstance(data, Mapping):
        for name, value in data.items():
            if "role" in key:
                yield str(name)
            yield from _roles_asked(value, str(name))
    elif isinstance(data, list | tuple | set | frozenset):
        for value in data:
            yield from _roles_asked(value, key)
    elif isinstance(data, str) and "role" in key:
        yield data


def test_only_an_allowance_of_the_level_asks_for_the_role() -> None:
    """A band or a fund that asked for it would not see the category.

    Those rules read the roles as stated: they go by the category.
    """
    for summary in list_contracts():
        ccnl = load_ccnl(summary.ccnl_id)
        rules = (ccnl.parameters, ccnl.work_rules)
        dumps = [r.model_dump(mode="json") for r in rules if r is not None]

        assert "quadro" not in set(_roles_asked(dumps)), summary.ccnl_id
