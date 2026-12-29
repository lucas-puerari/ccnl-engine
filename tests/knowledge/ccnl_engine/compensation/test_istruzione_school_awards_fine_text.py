"""School-awarded amounts and the ATA disciplinary fine.

2007 Art. 33 p. 39 and Art. 9 p. 16 leave the award to the institution;
2024 Art. 30 pp. 45-46 and Art. 46 p. 66 leave accessory amounts to
supplementary bargaining. 2024 Art. 24 p. 32 caps a fine at four hours.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import DisciplinaryFineEvent
from ccnl_engine.inputs import WorkerCategory
from ccnl_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.ccnl_engine.employment.builders import march_run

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


def test_ata_fine_capped_at_four_hours() -> None:
    """2026 A2 p. 18: 18,175.08/12 = 1,514.59; A5 p. 17: CIA 88.80.

    Art. 24 p. 32: four hours of retribuzione. The lower statutory cap
    is four hours of base salary: 1,514.59 / 156 x 4 = 38.84, without CIA.
    An employer-imposed EUR 80 fine cannot withhold more than EUR 38.84.
    """
    result = march_run(
        "istruzione-ricerca-aran",
        "COLLABORATORE_SCOLASTICO",
        WorkerCategory.OPERAIO,
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal("80.00")),
    )
    assert [
        item.amount for item in result.pay_items if "disciplinary_fine" in item.item_id
    ] == [Decimal("38.84")]
    assert "disciplinary_fine_above_cap" in {issue.code for issue in result.issues}
