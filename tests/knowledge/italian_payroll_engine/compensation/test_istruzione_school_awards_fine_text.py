"""School-awarded amounts and the ATA disciplinary fine.

2007 Art. 33 p. 39 and Art. 9 p. 16 leave the award to the institution;
2024 Art. 30 pp. 45-46 and Art. 46 p. 66 leave accessory amounts to
supplementary bargaining. 2024 Art. 24 p. 32 caps a fine at four hours.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


@pytest.mark.parametrize(
    ("clause", "amount"),
    [
        ("functional_roles", "65.00"),
        ("high_risk_projects", "75.00"),
        ("school_local", "85.00"),
        ("tutor_research", "95.00"),
    ],
)
def test_school_negotiated_award(clause: str, amount: str) -> None:
    """The negotiated EUR 65, 75, 85 or 95 is the award, not a national rate."""
    result = march_run(
        "istruzione-ricerca-aran",
        "DOCENTE_SECONDARIA",
        WorkerCategory.IMPIEGATO,
        BonusEvent(date(2026, 3, 10), Decimal(amount)),
    )
    assert sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal(amount), clause


def test_ata_fine_waits_for_the_hour_of_the_cap() -> None:
    """Art. 24 p. 32: at most four hours of retribuzione.

    No clause says how the hour of the month's pay is found: the engine does
    not work the cap out, and says so.
    """
    result = march_run(
        "istruzione-ricerca-aran",
        "COLLABORATORE_SCOLASTICO",
        WorkerCategory.OPERAIO,
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal("80.00")),
    )
    assert "disciplinary_fine_cap_unchecked" in {i.code for i in result.issues}
    assert [
        item.amount for item in result.pay_items if "disciplinary_fine" in item.item_id
    ] == [Decimal("80.00")]
