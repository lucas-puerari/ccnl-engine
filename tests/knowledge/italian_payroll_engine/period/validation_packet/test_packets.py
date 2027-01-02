"""The input packets of the verified CCNLs, replayed through the engine.

Each verified CCNL (the three pilots, Ristorazione collettiva, Turismo,
Pubblici esercizi, the ANCE operai, the Cooperative sociali and the two
Logistica Confetra), the Autoscuole, the Metalmeccanica Confapi, the Terme, the
Studi professionali, the Industria turistica, the Pulizia artigianato, the
Multiservizi of the cooperatives, the Terziario Confesercenti, the
Distribuzione moderna, the Informatica Unimatica, the Acconciatura ed estetica,
the Area comunicazione, the Chimica affini Unionchimica, the Chimica
farmaceutica of Federchimica, the Area meccanica of the crafts, the building
crafts, cooperatives and PMI, the operai agricoli, the nursery schools of FISM,
the social care of UNEBA, the porters of Confedilizia and the three of domestic
work, has a packet for each scenario of the minimum set of the validation
review, ready to hand to a payroll provider. Until a provider
computes them they are ``engine_provisional``: valid, covering nothing, and
pinned to what the engine computes today. A packet a provider has computed
covers the totals it matched.
"""

from __future__ import annotations

import json
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.inputs import InailCoverage
from scripts.documentation.validation_matrix.generate import matrix
from scripts.provenance.reference_case.check import CASES_DIR, load_case
from scripts.provenance.reference_case.generated import is_generated, packet_of
from scripts.provenance.replay.check import input_errors
from scripts.provenance.validation_packet.check import (
    SCENARIOS,
    check_all,
    coverage,
)
from tests.knowledge.italian_payroll_engine.period.services.test_observed_replay import (  # noqa: E501
    _request,
)
from tests.knowledge.italian_payroll_engine.period.validation_packet.runner import (
    FOLDER,
    READER_OF,
    compute,
    compute_result,
    rewrite,
    values,
)

if TYPE_CHECKING:
    from pathlib import Path

_PILOTS = (
    "commercio-confcommercio",
    "metalmeccanico-federmeccanica",
    "edilizia-ance-impiegati",
    "edilizia-ance",
    "cooperative-sociali",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
    "turismo-federalberghi",
    "turismo-federalberghi-alberghi-minori",
    "pubblici-esercizi-fipe-angem",
    "logistica-trasporto-confetra",
    "logistica-trasporto-confetra-viaggiante",
    "autoscuole-unasca",
    "aziende-termali-federterme",
    "metalmeccanico-confapi",
    "studi-professionali-confprofessioni",
    "industria-turistica-federturismo",
    "pulizia-artigianato-confartigianato",
    "acconciatura-estetica-confartigianato",
    "comunicazione-artigianato-confartigianato",
    "chimica-affini-pmi-unionchimica",
    "chimica-farmaceutica-federchimica",
    "metalmeccanico-artigianato",
    "operai-agricoli-florovivaisti",
    "impiegati-tecnici-agricoli",
    "legno-lapidei-artigianato-confartigianato",
    "edilizia-artigianato-cna",
    "gomma-plastica-federazione-gomma-plastica",
    "edilizia-cooperative-ancpl",
    "edilizia-pmi-confapi-aniem",
    "istituzioni-servizi-socio-assistenziali-anaste",
    "tessile-smi",
    "vigilanza-privata-assiv",
    "bancari-abi",
    "portieri-fabbricati-confedilizia",
    "multiservizi-cooperative-confapi",
    "scuole-materne-fism",
    "uneba-uneba",
    "terziario-confesercenti",
    "dmo-federdistribuzione",
    "informatica-pmi-unimatica",
    "lavoro-domestico-convivente",
    "lavoro-domestico-convivente-orario-ridotto",
    "lavoro-domestico-non-convivente",
    "sanita-privata-aiop-aris",
)
#: CCNLs without a pension fund of the sector: Terme, art. 76 II, dissolved; UNEBA,
#: art. 79, ANASTE and the private hospitals, art. 74, not chosen yet.
_NO_PENSION_FUND = frozenset({
    "aziende-termali-federterme",
    "istituzioni-servizi-socio-assistenziali-anaste",
    "sanita-privata-aiop-aris",
    "uneba-uneba",
})
_CARE_HOMES = "istituzioni-servizi-socio-assistenziali-anaste"
_CATERING = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
#: Worksheets worked out by hand from the signed text, by CCNL.
_HAND_ORACLES = {
    f"{ccnl}_ordinary_month_hand_oracle": ccnl
    for ccnl in ("bancari-abi", "sanita-privata-aiop-aris")
}
#: Additional runs of a scenario, e.g. a provider on its own pay table.
_EXTRA = {
    "portieri-fabbricati-confedilizia_ordinary_month_assistant",
    "portieri-fabbricati-confedilizia_ordinary_month_office",
    "industria-turistica-federturismo_ordinary_month_imprese_viaggi",
    "autoscuole-unasca_ordinary_month_own_table",
    "scuole-materne-fism_ordinary_month_auxiliary",
    "scuole-materne-fism_ordinary_month_coordinator",
    "aziende-termali-federterme_ordinary_month_own_table",
    "chimica-farmaceutica-federchimica_ordinary_month_own_table",
    "commercio-confcommercio_ordinary_month_own_table",
    "logistica-trasporto-confetra-viaggiante_ordinary_month_own_table",
    "logistica-trasporto-confetra_ordinary_month_own_table",
    "operai-agricoli-florovivaisti_ordinary_month_own_table",
    "impiegati-tecnici-agricoli_ordinary_month_own_table",
    "legno-lapidei-artigianato-confartigianato_ordinary_month_own_table",
    "gomma-plastica-federazione-gomma-plastica_ordinary_month_own_table",
    "tessile-smi_ordinary_month_own_table",
    "vigilanza-privata-assiv_ordinary_month_own_table",
    "bancari-abi_ordinary_month_own_table",
    "bancari-abi_ordinary_month_typed_pay",
    *_HAND_ORACLES,
    "sanita-privata-aiop-aris_ordinary_month_typed_pay",
    f"{_CATERING}_ordinary_month_own_table",
    f"{_CATERING}_ordinary_month_own_table_october",
    "pubblici-esercizi-fipe-angem_ordinary_month_own_table",
    "terziario-confesercenti_ordinary_month_own_table",
    "turismo-federalberghi_ordinary_month_own_table",
}
#: Facts the inputs of a packet can state: none may block its run.
_STATEABLE = frozenset({
    "seniority",
    "opening_state",
    "facts.family_composition",
    "sector",
    "contractual_funds",
    "tfr_fund",
    "provincial_pay_element",
})
_PACKETS: dict[str, dict[str, Any]] = {
    path.stem: json.loads(path.read_text(encoding="utf-8"))
    for path in sorted(FOLDER.glob("*.json"))
}


def test_every_verified_ccnl_has_a_packet_for_every_scenario() -> None:
    """One file for each CCNL and scenario, named after both, and `_EXTRA`."""
    minimum = {f"{c}_{s}" for c in _PILOTS for s in SCENARIOS}
    assert set(_PACKETS) == minimum | _EXTRA
    assert all(p["inputs"]["scenario"] in k for k, p in _PACKETS.items())


#: A provider computes every total of domestic work; the cost is its sum.
_DOMESTIC = tuple(c for c in _PILOTS if c.startswith("lavoro-domestico"))
_PROVIDED = {
    **{f"{ccnl}_ordinary_month": tuple(READER_OF) for ccnl in _DOMESTIC},
    **{name: tuple(READER_OF) for name in _EXTRA if _CATERING in name},
    "industria-turistica-federturismo_ordinary_month": tuple(READER_OF),
    "industria-turistica-federturismo_ordinary_month_imprese_viaggi": tuple(READER_OF),
    "pulizia-artigianato-confartigianato_ordinary_month": tuple(READER_OF),
    "acconciatura-estetica-confartigianato_ordinary_month": tuple(READER_OF),
    "comunicazione-artigianato-confartigianato_ordinary_month": tuple(READER_OF),
    "chimica-affini-pmi-unionchimica_ordinary_month": tuple(READER_OF),
    "dmo-federdistribuzione_ordinary_month": tuple(READER_OF),
    "edilizia-artigianato-cna_ordinary_month": tuple(READER_OF),
    "edilizia-cooperative-ancpl_ordinary_month": tuple(READER_OF),
    "edilizia-pmi-confapi-aniem_ordinary_month": tuple(READER_OF),
    "metalmeccanico-artigianato_ordinary_month": tuple(READER_OF),
    "portieri-fabbricati-confedilizia_ordinary_month": tuple(READER_OF),
    "portieri-fabbricati-confedilizia_ordinary_month_assistant": tuple(READER_OF),
    "portieri-fabbricati-confedilizia_ordinary_month_office": tuple(READER_OF),
    "terziario-confesercenti_ordinary_month_own_table": tuple(READER_OF),
    "informatica-pmi-unimatica_ordinary_month": tuple(READER_OF),
    "turismo-federalberghi-alberghi-minori_ordinary_month": tuple(READER_OF),
    "multiservizi-cooperative-confapi_ordinary_month": tuple(READER_OF),
    "scuole-materne-fism_ordinary_month": tuple(READER_OF),
    "uneba-uneba_ordinary_month": tuple(READER_OF),
    "scuole-materne-fism_ordinary_month_auxiliary": tuple(READER_OF),
    "scuole-materne-fism_ordinary_month_coordinator": tuple(READER_OF),
    "autoscuole-unasca_ordinary_month": ("net", "tax", "tfr"),
    "autoscuole-unasca_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "aziende-termali-federterme_ordinary_month": ("net", "tax", "tfr"),
    "aziende-termali-federterme_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "operai-agricoli-florovivaisti_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "operai-agricoli-florovivaisti_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "tessile-smi_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "bancari-abi_ordinary_month_typed_pay": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "sanita-privata-aiop-aris_ordinary_month_typed_pay": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "vigilanza-privata-assiv_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    f"{_CARE_HOMES}_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "legno-lapidei-artigianato-confartigianato_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "legno-lapidei-artigianato-confartigianato_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "impiegati-tecnici-agricoli_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "impiegati-tecnici-agricoli_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "gomma-plastica-federazione-gomma-plastica_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "tessile-smi_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "vigilanza-privata-assiv_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "gomma-plastica-federazione-gomma-plastica_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "chimica-farmaceutica-federchimica_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "chimica-farmaceutica-federchimica_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "commercio-confcommercio_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "commercio-confcommercio_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "terziario-confesercenti_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "metalmeccanico-confapi_ordinary_month": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "net",
        "tax",
        "tfr",
    ),
    "studi-professionali-confprofessioni_ordinary_month": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "net",
        "tax",
        "tfr",
    ),
    "cooperative-sociali_ordinary_month": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "net",
        "tax",
        "tfr",
    ),
    "logistica-trasporto-confetra_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "logistica-trasporto-confetra_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "logistica-trasporto-confetra-viaggiante_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "logistica-trasporto-confetra-viaggiante_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "pubblici-esercizi-fipe-angem_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "pubblici-esercizi-fipe-angem_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "turismo-federalberghi_ordinary_month": (
        "employee_contributions",
        "employer_contributions",
        "net",
        "tax",
        "tfr",
    ),
    "turismo-federalberghi_ordinary_month_own_table": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "tfr",
    ),
    "edilizia-ance-impiegati_ordinary_month": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "net",
        "tax",
        "tfr",
    ),
    "edilizia-ance_ordinary_month": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "net",
        "tax",
        "tfr",
    ),
    "metalmeccanico-federmeccanica_ordinary_month": (
        "base_salary",
        "employee_contributions",
        "gross",
        "net",
        "tax",
        "tfr",
    ),
    "metalmeccanico-federmeccanica_termination": (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "employer_cost",
        "gross",
        "net",
        "tax",
        "tfr",
    ),
}


def test_the_packets_are_valid_and_cover_only_provider_outputs() -> None:
    """Provider coverage stays exact; a worksheet counts only as a hand oracle."""
    assert check_all(FOLDER) == []
    assert coverage(FOLDER) == {
        (_PACKETS[name]["inputs"]["ccnl_id"], output, "provider output")
        for name, outputs in _PROVIDED.items()
        for output in outputs
    } | {
        (ccnl, output, "hand oracle")
        for ccnl in _HAND_ORACLES.values()
        for output in ("gross", "employer_contributions", "tfr", "employer_cost")
    }
    for name, packet in _PACKETS.items():
        kind = "provider_output" if name in _PROVIDED else "engine_provisional"
        if name in _HAND_ORACLES:
            kind = "hand_oracle"
        assert packet["artifact"]["kind"] == kind, name


def test_no_cost_is_covered_over_a_gross_that_is_not() -> None:
    """The employer cost adds up the gross: typed by us, it proves neither."""
    for name in _PROVIDED:
        result = {o["output"]: o["result"] for o in _PACKETS[name]["outputs"]}
        if result["gross"] == "pending":
            assert result["employer_cost"] == "pending", name


def test_the_employer_cost_packets_compare_the_employer_side() -> None:
    """Employer contributions, TFR and employer cost, with the fund of the CCNL."""
    for ccnl in _PILOTS:
        packet = _PACKETS[f"{ccnl}_employer_cost"]
        assert [o["output"] for o in packet["outputs"]] == [
            "employer_contributions",
            "tfr",
            "employer_cost",
        ]
        without = packet["inputs"]["pension_fund"] == "none"
        # These elective pension fund cases do not enrol.
        assert without == (
            ccnl in _NO_PENSION_FUND or ccnl in {"bancari-abi", "tessile-smi"}
        )


@pytest.mark.parametrize("name", sorted(_PACKETS))
def test_the_engine_reproduces_the_provisional_values(name: str) -> None:
    """Each value is what the engine computes today, within the tolerance.

    A change of the engine that moves a value fails here; when the change
    is meant, rewrite the packets with the runner and its ``--reason``.

    D1: a packet blocks only on what the engine does not compute yet.  The
    inputs state every fact of ``_STATEABLE``; what still blocks a packet is
    a limitation or an issue of the engine.
    """
    packet = _PACKETS[name]
    outputs = packet["outputs"]
    result = compute_result(packet["inputs"])
    found = values(result, [o["output"] for o in outputs])

    assert not {b.detail for b in result.blockers} & _STATEABLE

    for output in outputs:
        gap = abs(found[output["output"]] - Decimal(output["value"]))
        assert gap <= Decimal(output["tolerance"]), (output["output"], found)


def test_the_packet_of_a_reference_case_is_pinned_to_the_cent() -> None:
    """Its causes explain an exact difference, so no cent of the engine moves."""
    cases = [load_case(path) for path in sorted(CASES_DIR.glob("*.json"))]
    packets = [packet_of(case) for case in cases if is_generated(case)]

    for packet in packets:
        stated = {o["output"]: Decimal(o["value"]) for o in packet["outputs"]}
        assert compute(packet["inputs"], list(stated)) == stated


def test_the_packets_cover_every_verified_ccnl() -> None:
    """A CCNL that becomes verified gets its packets in the same change."""
    rows = matrix()

    verified = {
        c for c, r in rows.items() if r.readiness in {"ai_verified", "human_verified"}
    }
    assert verified
    assert verified <= set(_PILOTS)


@pytest.mark.parametrize("rate", ["12.50", "0", "not_applicable"])
def test_packet_inail_position_reaches_the_employer(rate: str) -> None:
    """The per-mille rate or explicit exemption survives schema and replay."""
    inputs = _PACKETS["commercio-confcommercio_ordinary_month"]["inputs"] | {
        "inail_rate": rate
    }
    assert input_errors({k: v for k, v in inputs.items() if k != "scenario"}) == []
    found = compute_result(inputs)
    assert not any(b.detail == "inail_rate" for b in found.blockers)
    assert _request(inputs).employer.inail_rate == (
        InailCoverage.NOT_APPLICABLE if rate == "not_applicable" else Decimal(rate)
    )


@pytest.mark.parametrize("rate", [None, 12.5, "NaN", "Infinity", "-1", "bogus"])
def test_packet_rejects_invalid_inail_position(rate: object) -> None:
    """An invalid or unsubstantiated value cannot bypass the input gate."""
    inputs = _PACKETS["commercio-confcommercio_ordinary_month"]["inputs"] | {
        "inail_rate": rate
    }
    assert any(
        "inail_rate" in error
        for error in input_errors({k: v for k, v in inputs.items() if k != "scenario"})
    )


def test_a_rewrite_needs_a_reason_and_records_it(tmp_path: Path) -> None:
    """A moved value is accepted only with a reason, dated in the review."""
    name = "edilizia-ance_employer_cost"
    packet = dict(_PACKETS[name])
    packet["outputs"] = [{**o, "value": "0.00"} for o in packet["outputs"]]
    (tmp_path / f"{name}.json").write_text(json.dumps(packet), encoding="utf-8")
    with pytest.raises(ValueError, match="reason"):
        rewrite(tmp_path, reason=" ", today=date(2026, 10, 25))

    assert rewrite(tmp_path, reason="test", today=date(2026, 10, 25)) == [name]
    written = json.loads((tmp_path / f"{name}.json").read_text(encoding="utf-8"))
    assert written["review"]["rewritten_because"] == "test"
    assert written["review"]["date"] == "2026-10-25"
    assert rewrite(tmp_path, reason="again", today=date(2026, 10, 26)) == []
