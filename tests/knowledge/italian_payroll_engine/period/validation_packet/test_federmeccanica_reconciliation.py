"""Independent arithmetic and the provider gate for the C3 March 2026 packet.

The provider records only the totals it computes; the others stay pending
and cover nothing.
"""

import json
from decimal import ROUND_DOWN, ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any, cast

import pytest

from italian_payroll_engine.results import TOTALS, compare_totals
from tests.knowledge.italian_payroll_engine.period.validation_packet.runner import (
    FOLDER,
    compute_result,
)

_ROOT = Path(__file__).resolve().parents[5]
_PACKET = FOLDER / "metalmeccanico-federmeccanica_ordinary_month.json"
_CENT = Decimal("0.01")


def _money(amount: Decimal) -> Decimal:
    return amount.quantize(_CENT, rounding=ROUND_HALF_UP)


def _source(path: str) -> dict[str, Any]:
    return cast(
        "dict[str, Any]",
        json.loads((_ROOT / "src/italian_payroll_engine/knowledge" / path).read_text()),
    )


def _hand(inputs: dict[str, Any]) -> dict[str, Decimal]:
    agreement = _source("agreement/metalmeccanico-federmeccanica.json")
    level = next(
        row for row in agreement["levels"] if row["code"] == inputs["level_code"]
    )
    minimum = next(
        row
        for row in level["base_salary"]["periods"]
        if row["valid_from"] <= "2026-03-01" < row["valid_until"]
    )
    assert (
        minimum["provenance"]["location"]["source_document"]["document_id"]
        == "uilm-2025"
    )
    # C3 verbale 12/06/2025 p. 1: 2158.26; the one fixed allowance is of who
    # handles cash, not of this worker. No variable pay or pension fund in the inputs.
    base = Decimal(minimum["value"])
    assert [a["role"] for a in level["fixed_allowances"]] == ["maneggio_denaro"]
    gross = base
    inps = _source("contribution/2026/industria.json")["inps"]
    employee_rate = Decimal(
        next(t for t in inps["employee_tiers"] if t["max_employees"] is None)["rate"]
    )
    employer_tier = next(t for t in inps["employer_tiers"] if t["max_employees"] == 50)
    employer_rate = Decimal(employer_tier["rate_by_category"][inputs["category"]])
    # INPS monthly base is rounded to whole euro; components rounded each:
    # employee 2158 * 9.19% = 198.32, CIGS .30% = 6.47 => 204.79;
    # employer IVS 23.81% = 513.82, other 5.25% = 113.30 => 627.12.
    base_inps = gross.quantize(Decimal(1), rounding=ROUND_HALF_UP)
    employee_ivs = Decimal(
        next(t for t in inps["employee_tiers"] if t["max_employees"] is None)[
            "ivs_rate"
        ]
    )
    employer_ivs = Decimal(employer_tier["ivs_rate"])
    employee = _money(base_inps * employee_ivs) + _money(
        base_inps * (employee_rate - employee_ivs)
    )
    employer_inps = _money(base_inps * employer_ivs) + _money(
        base_inps * (employer_rate - employer_ivs)
    )
    fund = agreement["parameters"]["health_funds"][0]
    fund_monthly = Decimal(fund["employer"]["monthly"]["periods"][0]["value"])
    solidarity = _money(fund_monthly * Decimal(fund["solidarity_rate"]))
    # Metasalute 13.00 is an employer benefit; its 10% solidarity (1.30)
    # is an employer contribution, INAIL 2158.26 * 9.5/1000 = 20.50.
    premium = _money(gross * Decimal(inputs["inail_rate"]) / 1000)
    employer = employer_inps + solidarity + premium

    sector = _source("sector/2026/industria.json")
    # Jan-Mar taxed on rounded actual monthly INPS; the remaining ten
    # withholding slots (Apr-Dec + 13th) projected at the current rate on
    # unrounded gross. Annual taxable = 25394.82, not 13 * monthly taxable.
    forecast = _money(3 * (gross - employee) + 10 * gross * (1 - employee_rate))
    brackets = sector["irpef_brackets"]
    annual_gross_tax = _money(forecast * Decimal(brackets[0]["rate"]))
    deduction = _source("irpef/work_deduction/2026.json")["work_deduction"]
    # Art. 13 ratio truncated to four places: 2605.18/13000 -> .2003;
    # 1910 + 1190 * .2003 + 65 = 2213.36.
    ratio = (
        (Decimal(deduction["detr_mid"]) - forecast) / Decimal(deduction["detr_b_span"])
    ).quantize(Decimal("0.0001"), rounding=ROUND_DOWN)
    work = _money(
        Decimal(deduction["detr_a"])
        + Decimal(deduction["detr_b_coeff"]) * ratio
        + Decimal(deduction["detr_increment"])
    )
    credit = Decimal(sector["ulteriore_detrazione"]["max_amount"])
    # March has 31/365 days. Period IRPEF: 1953.47 * 23% = 449.30;
    # 2213.36 * 31/365 = 187.98; 1000 * 31/365 = 84.93; tax = 176.39.
    tax = (
        _money((gross - employee) * Decimal(brackets[0]["rate"]))
        - _money(work * 31 / 365)
        - _money(credit * 31 / 365)
    )
    assert annual_gross_tax == Decimal("5840.81")
    # Art. 2120 and L. 297/1982: 2158.26 / 13.5 - 2158 * 0.005 = 149.08.
    tfr = _money(
        gross / Decimal(sector["tfr"]["accrual_divisor"])
        - base_inps * Decimal(sector["tfr"]["additional_ivs"]["rate"])
    )
    return {
        "base_salary": base,
        "gross": gross,
        "employee_contributions": employee,
        "employer_contributions": employer,
        "tax": tax,
        "net": gross - employee - tax,
        "tfr": tfr,
        "employer_cost": gross + employer + tfr + fund_monthly,
    }


def _provider_comparison(packet: dict[str, Any]) -> list[Any] | None:
    provider = packet["provider"]
    if provider is None:
        assert packet["provider_status"] == "pending_provider"
        return None
    assert packet["provider_status"] == "reconciled"
    assert set(provider) == {
        "totals",
        "pending",
        "progressivi",
        "excluded_items",
        "perimeter",
        "tolerances",
        "date",
        "reason",
        "closure_evidence",
        "artifact_sha256",
        "provider_version",
    }
    computed = set(provider["totals"])
    assert computed
    assert computed | set(provider["pending"]) == set(TOTALS)
    assert not computed & set(provider["pending"])
    assert set(provider["perimeter"]) == computed
    assert set(provider["tolerances"]) == computed
    for output in packet.get("outputs", []):
        if output["output"] in computed:
            assert output["value"] == provider["totals"][output["output"]]
            assert output["result"] in {"match", "explained_difference"}
        else:
            assert output["result"] == "pending", output["output"]
    assert all(
        provider[k]
        for k in (
            "progressivi",
            "perimeter",
            "tolerances",
            "date",
            "reason",
            "closure_evidence",
            "artifact_sha256",
            "provider_version",
        )
    )
    assert isinstance(provider["excluded_items"], list)
    assert all(provider["perimeter"].values())
    assert all(Decimal(v) >= 0 for v in provider["tolerances"].values())
    assert len(provider["artifact_sha256"]) == 64
    result = compute_result(packet["inputs"])
    assert result.is_payable
    # compare_totals accepts one common tolerance; use each documented
    # tolerance separately so no total can hide behind a wider allowance.
    comparisons = [
        compare_totals(
            result,
            {key: Decimal(value)},
            tolerance=Decimal(provider["tolerances"][key]),
        )
        for key, value in provider["totals"].items()
    ]
    assert all(c.matches for c in comparisons), [
        (c.differences) for c in comparisons if not c.matches
    ]
    return comparisons


def test_hand_oracle_and_provider_gate() -> None:
    """The hand oracle, the engine and the provider agree within tolerance."""
    packet = json.loads(_PACKET.read_text())
    assert packet["assumptions"]["inail_rate"]
    assert {o["output"] for o in packet["outputs"]} == set(TOTALS)
    expected = _hand(packet["inputs"])
    result = compute_result(packet["inputs"])
    assert result.is_payable
    for output in packet["outputs"]:
        name = output["output"]
        gap = abs(expected[name] - Decimal(output["value"]))
        assert gap <= Decimal(output["tolerance"]), (name, expected[name])
        assert compare_totals(
            result, {name: expected[name]}, tolerance=Decimal(output["tolerance"])
        ).matches, name
    assert _provider_comparison(packet)


def test_provider_gate_rejects_incomplete_or_divergent_output() -> None:
    """A complete mock exercises the gate without posing as provider evidence."""
    packet = json.loads(_PACKET.read_text())
    del packet["outputs"]
    packet["provider"] = {"totals": {}}
    with pytest.raises(AssertionError):
        _provider_comparison(packet)
    packet["provider_status"] = "reconciled"
    packet["provider"] = {
        "totals": {k: str(v) for k, v in _hand(packet["inputs"]).items()},
        "pending": [],
        "progressivi": {
            "opening": "zero_balances_at_january",
            "jan_feb": "same ordinary inputs",
        },
        "excluded_items": ["no variable pay"],
        "perimeter": dict.fromkeys(TOTALS, "March run"),
        "tolerances": dict.fromkeys(TOTALS, "0.01"),
        "date": "2026-03-31",
        "reason": "same synthetic inputs",
        "closure_evidence": "signed comparison",
        "artifact_sha256": "a" * 64,
        "provider_version": "test-only",
    }
    assert _provider_comparison(packet)
    packet["provider"]["totals"]["net"] = "0.00"
    with pytest.raises(AssertionError):
        _provider_comparison(packet)
    packet["provider"]["totals"].pop("net")
    with pytest.raises(AssertionError):
        _provider_comparison(packet)
