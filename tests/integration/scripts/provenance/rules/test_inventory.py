"""The rule inventory scans every dataset whose records the engine reads."""

from __future__ import annotations

import json

from scripts.provenance.rules import FISCAL_DATASETS, KNOWLEDGE_DIR, inventory

#: Datasets of the bundle that hold no payable rule: the agreements are
#: scanned apart; the others are indexes, registries and the census.
_NOT_RULES = {"agreement", "capability", "census", "limitation", "pay_item"}


def _has_provenance(data: object) -> bool:
    if isinstance(data, dict):
        return "provenance" in data or any(_has_provenance(v) for v in data.values())
    if isinstance(data, list):
        return any(_has_provenance(v) for v in data)
    return False


def test_every_dataset_with_provenance_is_scanned() -> None:
    """A dataset of sourced records the inventory skips would hide its rules."""
    with_records = {
        path.relative_to(KNOWLEDGE_DIR).parts[0]
        for path in KNOWLEDGE_DIR.rglob("*.json")
        if path.parent != KNOWLEDGE_DIR
        and _has_provenance(json.loads(path.read_text(encoding="utf-8")))
    }

    assert with_records - _NOT_RULES <= set(FISCAL_DATASETS)


def test_the_insured_absences_are_in_the_inventory() -> None:
    """The insured absences, the recall to arms and the work injury."""
    paths = {
        rule.path for rule in inventory() if rule.file == "absence/insured/rates.json"
    }

    assert paths == {
        "maternity",
        "paternity",
        "gender_violence",
        "military_recall",
        "parental",
        "disability_permit",
        "extraordinary_leave",
        "injury",
        "wage_guarantee",
        "wage_guarantee.farm",
    }


def test_each_fund_listed_by_sector_is_a_rule() -> None:
    """A CCNL may list its solidarity funds by INPS sector, or state the only one."""
    paths = {
        (rule.file.rsplit("/", 1)[-1].removesuffix(".json"), rule.path)
        for rule in inventory()
        if rule.path.startswith("solidarity_fund")
    }

    assert paths > {
        ("comunicazione-artigianato-confartigianato", "solidarity_funds[0]"),
        ("telecomunicazioni-asstel", "solidarity_funds[3]"),
        ("pulizia-artigianato-confartigianato", "solidarity_fund"),
    }


def test_each_element_of_a_provincial_table_is_a_rule() -> None:
    """An allowance feeds the territorial supplement, a fund rate the funds."""
    rules = {
        rule.path: rule
        for rule in inventory()
        if rule.file == "territorial/edilizia-industria/roma.json"
    }

    assert rules["elements[0:evr]"].status == "verified"
    assert rules["elements[0:evr]"].capabilities == ("territorial_supplement",)
    fund = rules["elements[6:cassa_edile_contributi]"]
    assert (fund.status, fund.capabilities) == ("verified", ("contractual_funds",))
