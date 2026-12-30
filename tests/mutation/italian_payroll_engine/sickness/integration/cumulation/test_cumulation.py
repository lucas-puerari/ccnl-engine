"""The comporto of a fixed-term contract as a part of its planned length.

Autoscuole art. 41 c. 14: a third of the contract, at least 60 days.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.sickness.integration.contract.models import (
    ContractShareComporto,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )


def _cumulation(ccnl_id: str) -> SicknessCumulation:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.cumulation is not None
    return rules.sickness_rules.cumulation


_AUTOSCUOLE = _cumulation("autoscuole-unasca")


@pytest.mark.parametrize(
    ("months", "days"), [(1, 60), (6, 60), (7, 70), (24, 240)], ids=str
)
def test_a_third_of_the_contract(months: int, days: int) -> None:
    """Months of 30 days; the minimum up to six months."""
    assert _AUTOSCUOLE.fixed_term_cap(months) == days


def test_a_fraction_of_a_day_is_a_day() -> None:
    """A quarter of nine months: 67.5 days, 68."""
    share = _AUTOSCUOLE.fixed_term_comporto_share
    assert share is not None
    assert share.model_copy(update={"divisor": 4}).days(9) == 68


def test_the_planned_length_is_needed() -> None:
    """Without it the end of the pay is not known."""
    with pytest.raises(MissingRequiredFactError) as error:
        _AUTOSCUOLE.fixed_term_cap(None)
    assert str(error.value).startswith(
        "the CCNL sets the comporto of a fixed-term contract, and with it the end "
        "of the sick pay, as a part of its planned length: state "
        "FixedTerm.planned_months"
    )
    assert error.value.feature == "sickness"
    assert error.value.remediation == (
        "State the planned length of the contract in months."
    )


def test_the_other_caps_need_no_length() -> None:
    """Alimentari states its days, Chimica its term bands."""
    alimentari = _cumulation("alimentari-federalimentare")
    chimica = _cumulation("chimica-farmaceutica-federchimica")

    assert alimentari.fixed_term_cap(None) == alimentari.fixed_term_comporto_days
    assert chimica.fixed_term_cap(None) is None
    assert [c.scales_term for c in (_AUTOSCUOLE, chimica, alimentari)] == [
        True,
        True,
        False,
    ]


@pytest.mark.parametrize("field", ["divisor", "minimum_days"])
def test_a_part_and_a_minimum_are_at_least_one(field: str) -> None:
    """Zero is refused, one is not."""
    share = _AUTOSCUOLE.fixed_term_comporto_share
    assert share is not None
    values = share.model_dump()
    assert ContractShareComporto.model_validate(values | {field: 1})
    with pytest.raises(ValidationError):
        ContractShareComporto.model_validate(values | {field: 0})
