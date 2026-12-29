"""School overtime: 2007 Arts. 43, 54, 87; 2024 Arts. 43, 45, 78, 80.

Table E1.6 p. 255 fixes teacher hourly recovery, teaching and non-teaching
at EUR 55, 38.50 and 19.25 from January 2024. Table E1.7 p. 255
fixes assistant daytime additional hours at EUR 15.95. The later pay
agreements do not replace these rates.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_DAY = date(2026, 3, 10)


def _event_amount(level: str, event: OvertimeEvent | BonusEvent) -> Decimal:
    result = run(
        "regular",
        3,
        ccnl="istruzione-ricerca-aran",
        employment={"level_code": level},
        events=(event,),
    )
    return sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    )


def test_ata_unrecovered_authorized_hours_paid_in_cash() -> None:
    """2007 Art. 54 cc. 3-5 p. 55: 2 unrecouped hours x E1.7 EUR 15.95."""
    assert _event_amount(
        "ASSISTENTE", OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.WEEKDAY)
    ) == Decimal("31.90")


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        (OvertimeKind.RECOVERY_COURSE, "110.00"),
        (OvertimeKind.EXTRA_TEACHING, "77.00"),
        (OvertimeKind.EXTRA_NON_TEACHING, "38.50"),
    ],
)
def test_authorized_teacher_activities_from_table_e16(
    kind: OvertimeKind, expected: str
) -> None:
    """2024 E1.6 p. 255 and Art. 80 p. 94: 2 x 55 / 38.50 / 19.25.

    Art. 43 c. 12 p. 63 pays authorized extra activities; Art. 45
    p. 65 retains the existing extra-hour rules. One rate also applies
    to approved additional teaching beyond the teacher's obligation.
    """
    assert _event_amount(
        "DOCENTE_SECONDARIA", OvertimeEvent(_DAY, Decimal(2), kind=kind)
    ) == Decimal(expected)


def test_school_sports_project_amount_supplied_by_school() -> None:
    """2007 Art. 87 c. 2 p. 76 permits a project lump sum of EUR 120.

    2024 Art. 78 c. 7(b) p. 92 funds sports hours; the approved project
    determines whether its teacher receives this lump sum.
    """
    amount = _event_amount("DOCENTE_SECONDARIA", BonusEvent(_DAY, Decimal(120)))
    assert amount == Decimal("120.00")


def test_substitute_award_paid_from_school_fund() -> None:
    """2024 Art. 78 c. 7(e) p. 92: school-funded EUR 77 substitution award.

    This is the caller's approved fund amount, not an asserted national
    rate for every replacement hour.
    """
    amount = _event_amount("DOCENTE_SECONDARIA", BonusEvent(_DAY, Decimal(77)))
    assert amount == Decimal("77.00")


def test_tutor_training_lump_sum_supplied_by_school() -> None:
    """2007 Art. 43 c. 4 pp. 45-46 allows a EUR 80 agreed tutor lump sum."""
    amount = _event_amount("DOCENTE_SECONDARIA", BonusEvent(_DAY, Decimal(80)))
    assert amount == Decimal("80.00")
