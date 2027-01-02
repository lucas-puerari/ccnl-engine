"""Joint AIOP-ARIS CCNL Art. 61(c)(2, 3, 5), PDF pp. 91-92."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CCNL = "sanita-privata-aiop-aris"
_TABELLARE = {
    "D": Decimal("1953.87"),
    "B2": Decimal("1669.36"),
    "A1": Decimal("1506.44"),
}
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


@pytest.mark.parametrize(
    ("grade", "role", "code", "days", "gross"),
    [
        (
            "D",
            "intensive_or_procedure_eligible",
            "INTENSIVE_OR_PROCEDURE_DAY",
            "3",
            "1966.26",
        ),
        (
            "D",
            "infectious_clinical_eligible",
            "INFECTIOUS_CLINICAL_DAY",
            "3",
            "1969.35",
        ),
        ("B2", "infectious_support_eligible", "INFECTIOUS_SUPPORT_DAY", "3", "1672.45"),
        ("A1", "home_care_lower_band", "HOME_CARE_LOWER_DAY", "2.5", "1512.89"),
        ("D", "home_care_upper_band", "HOME_CARE_UPPER_DAY", "2", "1964.19"),
    ],
    ids=[
        "dialysis",
        "infectious-clinical",
        "infectious-support",
        "home-lower",
        "home-upper",
    ],
)
def test_only_qualifying_days_at_the_correct_rate(
    grade: str, role: str, code: str, days: str, gross: str
) -> None:
    """March: 3 x 4.13, 3 x 5.16, 3 x 1.03, 2.5 x 2.58 or 2 x 5.16.

    Add only those amounts to D 1,953.87, B2 1,669.36, or A1 1,506.44.
    Other attendance does not change the rate or number of days paid.
    Art. 73 p. 99 names none of these allowances, but p. 92 makes home care
    alone part of the "nozione di retribuzione": only that is in the TFR base.
    """
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code=grade,
        roles=frozenset({role}),
        facts=PeriodFacts(
            presence_days=20, qualifying_presence_days={code: Decimal(days)}
        ),
    )
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    assert result.period_gross == Decimal(gross)
    home = code.startswith("HOME_CARE")
    assert tfr.inputs["base"] == (Decimal(gross) if home else _TABELLARE[grade])


def test_home_service_can_cumulate_and_zero_is_known() -> None:
    """Two home visits and one intensive day add 10.32 + 4.13 to D 1,953.87."""
    held = frozenset({"home_care_upper_band", "intensive_or_procedure_eligible"})
    paid = commercio_run(
        facts=PeriodFacts(
            qualifying_presence_days={
                "HOME_CARE_UPPER_DAY": Decimal(2),
                "INTENSIVE_OR_PROCEDURE_DAY": Decimal(1),
            }
        ),
        ccnl_id=_CCNL,
        level_code="D",
        roles=held,
    )
    partial = commercio_run(
        facts=PeriodFacts(qualifying_presence_days={"HOME_CARE_UPPER_DAY": Decimal(0)}),
        ccnl_id=_CCNL,
        level_code="D",
        roles=held,
    )
    assert paid.period_gross == Decimal("1968.32")
    assert partial.period_gross == Decimal("1953.87")
    (issue,) = (
        i for i in partial.issues if i.code == "qualifying_presence_days_unknown"
    )
    assert "INTENSIVE_OR_PROCEDURE_DAY" in issue.message
    assert "HOME_CARE_UPPER_DAY" not in issue.message
