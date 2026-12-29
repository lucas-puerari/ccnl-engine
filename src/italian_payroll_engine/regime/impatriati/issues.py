"""The issue of an impatriati regime whose child condition is not stated."""

from __future__ import annotations

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

__all__ = ["IMPATRIATI_CHILD_UNKNOWN"]

#: The regime applies at 50% until the worker says whether c. 3 applies.
IMPATRIATI_CHILD_UNKNOWN = CalculationIssue(
    code="impatriati_minor_child_unknown",
    capability="irpef",
    message=(
        "the impatriati regime (D.Lgs. 209/2023 art. 5) is applied with 50% of "
        "the income taxable; with a minor child, or a child born or adopted "
        "during the regime, 40% is (c. 3): state ImpatriatiRegime.minor_child"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="minor_child",
)
