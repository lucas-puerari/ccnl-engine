"""The rates of a group of workers its sector table sets apart."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.contribution.insured_group.models import (
    InsuredGroup,
    with_insured_group,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.rate.models import InpsRates

_LOADED = present(load_year_rules(2026, TaxSector.TERZIARIO, 5).inps)
_SOURCE = _LOADED.insured_groups["fabbricati_portieri"].provenance


def _group(employee: str, employer: str, sickness: str) -> InsuredGroup:
    return InsuredGroup(
        employee_ivs_cut=Decimal(employee),
        employer_ivs_cut=Decimal(employer),
        employer_sickness_cut=Decimal(sickness),
        provenance=_SOURCE,
    )


def _rates(**groups: InsuredGroup) -> InpsRates:
    return _LOADED.model_copy(
        update={
            "employee_rate": Decimal("0.10"),
            "employee_ivs_rate": Decimal("0.09"),
            "employer_rate": Decimal("0.30"),
            "employer_ivs_rate": Decimal("0.24"),
            "employer_rate_by_category": {WorkerCategory.QUADRO: Decimal("0.28")},
            "insured_groups": groups,
        }
    )


def test_a_worker_of_no_group_pays_the_sector() -> None:
    """The rates are the same object, no group named."""
    rates = _rates(g=_group("0.01", "0.02", "0.03"))
    assert with_insured_group(rates, None) is rates
    assert rates.insured_group is None


def test_a_group_pays_less_by_its_cuts() -> None:
    """IVS cuts lower the IVS and the total; the sickness the total alone."""
    group = _group("0.01", "0.02", "0.03")
    rates = with_insured_group(_rates(g=group, other=_group("0", "0", "0")), "g")
    assert (rates.employee_rate, rates.employee_ivs_rate) == (
        Decimal("0.09"),
        Decimal("0.08"),
    )
    assert (rates.employer_rate, rates.employer_ivs_rate) == (
        Decimal("0.25"),
        Decimal("0.22"),
    )
    assert rates.employer_rate_by_category == {WorkerCategory.QUADRO: Decimal("0.23")}
    assert rates.insured_group == group


def test_the_sickness_cut_sets_the_cover() -> None:
    """A group that owes no sickness contribution is not insured for it."""
    assert not _group("0", "0", "0.0244").sickness_insured
    assert _group("0.01", "0.01", "0").sickness_insured


def test_an_unknown_group_is_an_error_of_the_data() -> None:
    """The message names the group and those of the year."""
    rates = _rates(b=_group("0", "0", "0"), a=_group("0", "0", "0"))
    with pytest.raises(DataIntegrityError) as raised:
        with_insured_group(rates, "x")
    assert str(raised.value).startswith(
        "meta.insured_groups names the group 'x', which the INPS rates of the "
        "year do not hold (['a', 'b'])"
    )


@pytest.mark.parametrize("year", [2026, 2027])
def test_the_groups_of_the_owners_of_buildings(year: int) -> None:
    """Tabella 7.20: 0.35 and 0.35 less and no 2.44; no 2.44 alone."""
    groups = present(load_year_rules(year, TaxSector.TERZIARIO, 5).inps).insured_groups
    assert {
        name: (g.employee_ivs_cut, g.employer_ivs_cut, g.employer_sickness_cut)
        for name, g in groups.items()
    } == {
        "fabbricati_portieri": (
            Decimal("0.0035"),
            Decimal("0.0035"),
            Decimal("0.0244"),
        ),
        "fabbricati_impiegati": (Decimal(0), Decimal(0), Decimal("0.0244")),
    }
