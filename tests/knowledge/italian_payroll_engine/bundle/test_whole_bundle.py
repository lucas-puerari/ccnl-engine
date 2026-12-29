"""Load every resource of the knowledge manifest through its typed loader.

Each dataset has its own tests; this one walks the manifest once and reads
every resource the way the engine does, so a file that no longer validates
against its model, or a dataset added without a loader, fails here.  The
ruleset hash of each file is checked by the loaders on the way.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.agreement.census.loaders import load_census
from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.agreement.family.loaders import load_family_catalog
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.capability.loaders import load_capability_catalog
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.family.loaders import load_family_deduction_rules
from italian_payroll_engine.irpef.work_deduction.loaders import (
    load_work_deduction_rules,
)
from italian_payroll_engine.limitation.loaders import load_engine_limitations
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.severance.loaders import (
    load_tfr_revaluation_rules,
    load_tfr_settlement_rules,
)
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.surtax.loaders import load_surtax_rules
from italian_payroll_engine.tax_credit.somma_esente.loaders import (
    load_somma_esente_rules,
)
from italian_payroll_engine.termination.naspi.loaders import load_naspi_dismissal_rules
from italian_payroll_engine.territorial.loaders import load_territorial_tables
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from scripts.provenance.rules import KNOWLEDGE_DIR

if TYPE_CHECKING:
    from collections.abc import Callable

_RESOURCES: list[dict[str, Any]] = json.loads(
    (KNOWLEDGE_DIR / "manifest.json").read_text(encoding="utf-8")
)["resources"]
#: Headcount of the load: every INPS tier list resolves at any size.
_HEADCOUNT = 10


def _year_rules(resource: dict[str, Any]) -> object:
    return load_year_rules(resource["year"], TaxSector(resource["scope"]), _HEADCOUNT)


_LOADERS: dict[str, Callable[[dict[str, Any]], object]] = {
    "agreement": lambda r: load_ccnl(r["scope"]),
    "agreement/family": lambda _: load_family_catalog(),
    "census": lambda r: load_census(r["scope"]),
    "calendar/holiday": lambda _: load_national_holidays(),
    "capability/registry": lambda r: load_capability_catalog(r["year"]),
    "contribution": _year_rules,
    "family": lambda r: load_family_deduction_rules(r["year"]),
    "limitation": lambda _: load_engine_limitations(),
    "pay_item": lambda _: load_policy_resolver(),
    "sector": _year_rules,
    "severance/revaluation": lambda r: load_tfr_revaluation_rules(r["year"]),
    "severance/settlement": lambda r: load_tfr_settlement_rules(r["year"]),
    "termination/naspi": lambda r: load_naspi_dismissal_rules(r["year"]),
    "sickness/indemnity": lambda _: load_sick_pay_rates(),
    "absence/insured": lambda _: load_insured_absence_rates(),
    "surtax/municipal": lambda r: load_surtax_rules(r["year"]),
    "surtax/regional": lambda r: load_surtax_rules(r["year"]),
    "tax_credit/somma_esente": lambda r: load_somma_esente_rules(r["year"]),
    "irpef/work_deduction": lambda r: load_work_deduction_rules(r["year"]),
    "variable_pay": lambda r: load_variable_pay_rules(r["year"]),
    "territorial": lambda r: load_territorial_tables(r["path"].split("/")[1]),
}


def test_every_dataset_has_a_loader() -> None:
    """A dataset added to the manifest must be added here with its loader."""
    assert {r["dataset"] for r in _RESOURCES} == set(_LOADERS)


def _load_error(resource: dict[str, Any]) -> str | None:
    """Return why the typed loader of ``resource`` fails.

    Returns:
        The error, ``None`` when the resource loads.
    """
    try:
        loaded = _LOADERS[resource["dataset"]](resource)
    except Exception as error:  # noqa: BLE001 - every failure is reported
        return f"{type(error).__name__}: {error}"
    return None if loaded is not None else "the loader returned None"


def test_every_resource_loads_through_its_loader() -> None:
    """The typed loader of the dataset reads and validates every resource."""
    failures = {r["path"]: err for r in _RESOURCES if (err := _load_error(r))}
    assert failures == {}
