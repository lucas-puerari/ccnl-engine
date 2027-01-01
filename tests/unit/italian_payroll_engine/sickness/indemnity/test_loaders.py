"""Bundled sick-pay rates load through the optional tax loaders."""

from __future__ import annotations

import importlib.resources
import json
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.sickness.indemnity.loaders import (
    load_sick_pay_rates,
    sick_pay_rates_from,
)

_FILE = "rates.json"


def _bundled() -> dict[str, Any]:
    pkg = importlib.resources.files("italian_payroll_engine.knowledge").joinpath(
        "sickness", "indemnity"
    )
    raw: dict[str, Any] = json.loads(pkg.joinpath(_FILE).read_text("utf-8"))
    return raw


class TestMiscCoverageGaps:
    """Bundled sick-pay rates."""

    def test_load_sick_pay_rates_returns_valid_rates(self) -> None:
        """The bundled table states every statutory field."""
        rates = load_sick_pay_rates()
        raw = _bundled()

        assert rates.carenza_days == raw["carenza_days"]
        assert rates.annual_max_days == raw["annual_max_days"]
        assert len(rates.bands) == len(raw["bands"])
        assert len(rates.coverage) == len(raw["coverage"])
        assert rates.description == raw["description"]
        assert rates.ruleset is not None
        assert rates.ruleset.id == "inps/sick-pay-rates"

    def test_indemnity_bands_carry_their_provenance_record(self) -> None:
        """The bands record is read from ``bands_provenance``, never left empty.

        The general bands and the regime of the pubblici esercizi cite the
        INPS page on the sickness indemnity: ``derived``.
        """
        rates = load_sick_pay_rates()
        record = rates.bands_provenance
        assert record is not None
        assert record.status is ProvenanceStatus.DERIVED
        assert record.location is not None
        year = rates.annual_max_provenance
        assert year is not None
        assert year.location is not None
        document = year.location.source_document
        assert document.document_id == "inps-circolare-145-1993"
        regime = rates.for_regime("pubblici_esercizi")
        assert regime.band_rate(4) == regime.band_rate(180) == Decimal("0.80")
        assert regime.bands_provenance is not None
        assert regime.bands_provenance.status is ProvenanceStatus.DERIVED


@pytest.mark.parametrize(
    "field", ["carenza_days", "bands", "annual_max_days", "coverage"]
)
def test_a_table_without_a_statutory_field_is_a_data_error(field: str) -> None:
    """A missing field names the file and the field; no default is taken."""
    raw = _bundled()
    del raw[field]

    with pytest.raises(DataIntegrityError, match=rf"{_FILE}.*{field}"):
        sick_pay_rates_from(raw, _FILE)


@pytest.mark.parametrize(
    ("field", "value"),
    [("carenza_days", -1), ("bands", []), ("annual_max_days", 0), ("coverage", [])],
)
def test_a_table_with_an_invalid_field_is_a_data_error(
    field: str, value: object
) -> None:
    """A value the model rejects is a data error of the file."""
    raw = _bundled()
    raw[field] = value

    with pytest.raises(DataIntegrityError, match=_FILE):
        sick_pay_rates_from(raw, _FILE)


def test_description_and_regime_tables_can_be_omitted() -> None:
    """An otherwise complete general table needs neither optional detail."""
    raw = _bundled()
    del raw["description"]
    del raw["regimes"]
    rates = sick_pay_rates_from(raw, _FILE)
    assert (rates.description, rates.regimes) == ("", ())


def test_the_fixed_term_rule_is_read_and_optional() -> None:
    """The bundle states D.L. 463/1983 art. 5; a table without it has none."""
    rates = sick_pay_rates_from(_bundled(), _FILE)
    assert rates.fixed_term is not None
    assert rates.fixed_term.short_work_days == 30
    raw = _bundled()
    del raw["fixed_term"]
    assert sick_pay_rates_from(raw, _FILE).fixed_term is None


def test_the_hospital_and_seasonal_rules_are_read_and_optional() -> None:
    """INPS circ. 132/2021 point 2.3, two fifths; D.L. 663/1979 art. 1 c. 6."""
    rates = sick_pay_rates_from(_bundled(), _FILE)
    assert rates.hospital is not None
    assert rates.hospital.share == Decimal("0.4")
    assert rates.seasonal is not None
    assert rates.seasonal.location is not None
    assert rates.seasonal.location.section == "Art. 1 c. 6"
    raw = _bundled()
    del raw["hospital"]
    del raw["seasonal"]
    bare = sick_pay_rates_from(raw, _FILE)
    assert (bare.hospital, bare.seasonal) == (None, None)


def test_every_record_of_the_table_is_read_from_its_own_key() -> None:
    """A direct call, so that no cached table stands for the parsing."""
    raw = _bundled()
    rates = sick_pay_rates_from(raw, _FILE)

    assert rates.description == raw["description"]
    assert rates.ruleset is not None
    assert rates.ruleset.id == "inps/sick-pay-rates"
    for record, key in (
        (rates.bands_provenance, "bands_provenance"),
        (rates.annual_max_provenance, "annual_max_provenance"),
    ):
        assert record is not None
        assert record.location is not None
        stated = raw[key]["location"]["source_document"]["document_id"]
        assert record.location.source_document.document_id == stated
    assert len(rates.regimes) == len(raw["regimes"]) == 3
    assert all(regime.provenance is not None for regime in rates.regimes)
