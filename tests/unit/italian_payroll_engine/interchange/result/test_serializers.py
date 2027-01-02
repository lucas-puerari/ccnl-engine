"""Export derived result values without recomputing a payment."""

from __future__ import annotations

import json
from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.interchange.result.serializers import result_to_json
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.version import __version__ as engine_version
from italian_payroll_engine.year.results import TaxYearResult
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    ResultBuilder,
    ledger_entry,
)


def test_period_json_materialises_derived_ledger_and_gross() -> None:
    """The JSON reader gets exact paid gross and a computed F24 line, not a method."""
    tax = ledger_entry("irpef", AccountKind.ORDINARY_TAX, Decimal("36.42")).model_copy(
        update={"remittance_code": "1001"}
    )
    period = replace(
        ResultBuilder(period_gross=Decimal("930.01"), ledger_entries=(tax,)).build(),
        unpaid_absence_deduction=Decimal("30.00"),
        recovered_advances=Decimal("12.50"),
    )
    text = result_to_json(period)
    payload = json.loads(text)
    assert payload["schema_version"] == 2
    assert payload["engine_version"] == engine_version
    assert payload["result"]["$type"] == "PeriodResult"
    assert payload["result"]["fields"]["period_gross"] == {"$decimal": "930.01"}
    assert payload["result"]["fields"]["payment_date"] == {"$date": "2026-01-28"}
    assert payload["result"]["fields"]["recovered_advances"] == {"$decimal": "12.50"}
    assert payload["derived"]["paid_gross"] == {"$decimal": "900.01"}
    (line,) = payload["derived"]["remittance_summary"]["$tuple"]
    assert line["$type"] == "RemittanceLine"
    assert line["fields"]["remittance_code"] == "1001"
    assert line["fields"]["amount"] == {"$decimal": "36.42"}
    assert text == json.dumps(payload, sort_keys=True)


def test_annual_json_has_totals_and_assessed_coverage_not_payslip_lines() -> None:
    """Annual results export aggregate values, retaining their nested result type."""
    period = ResultBuilder(
        period_gross=Decimal("930.01"),
        period_net=Decimal("810.71"),
        period_employer_cost=Decimal("1142.00"),
    ).build()
    result = TaxYearResult(
        (period,),
        PeriodState.zero(),
        mode=EngineMode.SIMULATION,
        tax_year=2026,
        payments=period.closing_state.cash.payments,
    )
    payload = json.loads(result_to_json(result))
    assert payload["result"]["$type"] == "TaxYearResult"
    derived = payload["derived"]
    assert derived["annual_gross"] == {"$decimal": "930.01"}
    assert derived["annual_net"] == {"$decimal": "810.71"}
    assert derived["annual_employer_cost"] == {"$decimal": "1142.00"}
    coverage = derived["coverage"]["fields"]
    (payment,) = coverage["assessed"]["$tuple"]
    assert payment["fields"]["payment_date"] == {"$date": "2026-01-28"}
    assert coverage["closed"] == coverage["uncovered"] == {"$tuple": []}
    assert "payslip_lines" not in derived
