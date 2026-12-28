"""Quickstart: reproduce the downloadable comparison case."""

import json
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

from ccnl_engine import PayrollEngine, PeriodInput
from ccnl_engine.inputs import request_from_json
from ccnl_engine.results import compare_totals

case = Path(__file__).resolve().parents[1] / "compare-case"
request = request_from_json((case / "request.json").read_text(), PeriodInput)
provider = json.loads((case / "provider.json").read_text())
engine = PayrollEngine.bundled()
result = engine.calculate_period(request)
assert result.is_payable, result.blockers
comparison = compare_totals(
    result,
    {key: Decimal(value) for key, value in provider["totals"].items()},
    tolerance=Decimal(provider["tolerance"]),
)
print(provider["label"])
print(
    f"Shared inputs: {request.employment.ccnl_id} {request.employment.level_code}, "
    f"{request.run.year}-{request.run.month:02d}, paid {request.payment_date}"
)
print(
    f"Category: {request.employment.category}; hours: {request.employment.weekly_hours}; "
    f"residence: {request.facts.regione}/{request.facts.comune_belfiore}; "
    f"current-year declaration: {request.current_year is not None}"
)
for difference in comparison.differences:
    capability = provider["decision_capabilities"][difference.total]
    decisions = [d for d in result.decisions if d.capability == capability]
    print(
        f"{difference.total}: provider {difference.expected}, engine {difference.engine}, "
        f"delta {difference.difference}, tolerance {comparison.tolerance}, "
        f"within {difference.within_tolerance}"
    )
    for decision in decisions:
        print(f"  decision {decision.reason_code}: {decision.rule}")
print(f"Not compared: {', '.join(comparison.not_compared)}")
print(f"Payable: {comparison.payable}; matches: {comparison.matches}")

# A missing fact prevents comparison; never treat incomplete totals as a match.
unknown = replace(request.facts, regione=None, comune_belfiore=None)
missing = engine.calculate_period(replace(request, facts=unknown))
assert not missing.is_payable
print("Missing residence: comparison stopped, not payable")
for blocker in missing.blockers:
    print(f"  blocker {blocker.code}: {blocker.detail}")
