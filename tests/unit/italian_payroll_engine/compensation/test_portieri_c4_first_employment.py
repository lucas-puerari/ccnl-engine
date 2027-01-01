"""C4 first-employment Table C (signed 2025 renewal, PDF p. 11).

For a full-time March 2026 month with no increments: first employment
EUR 1,290.52 versus ordinary C4 EUR 1,512.61, a EUR 222.09 difference.
The engine pays C4 after 12 months of effective service
(``test_effective_service``).
"""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.transition.rules import (
    transitioned_level,
)
from italian_payroll_engine.inputs import (
    Permanent,
)


def test_entry_rate_ends_at_the_last_published_year() -> None:
    """2028 pays 1342.66; no 2029 entry rate was printed, so redirect to C4."""
    agreement = load_ccnl("portieri-fabbricati-confedilizia")
    entry = agreement.level_by_code("C4_PRIMO_IMPIEGO")
    assert entry.base_salary.value_at(date(2027, 3, 1)) == Decimal("1316.33")
    assert entry.base_salary.value_at(date(2028, 3, 1)) == Decimal("1342.66")
    assert (
        transitioned_level(agreement, entry, Permanent(), date(2029, 1, 1), None).code
        == "C4"
    )
