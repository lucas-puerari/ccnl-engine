"""School additional hours and educational turns, 2019-2021 agreement.

Art. 80 p. 94 applies table E1.7 p. 255 and table E1.8 p. 256
from January 2024. The later pay agreements do not replace these tables.
Art. 51 c. 4 p. 52 of the 2007 agreement requires school authorization.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodResult
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.sickness.test_istruzione_school_sickness_text import (  # noqa: E501
    _pay as school_sickness_pay,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"
_DAY = date(2026, 3, 10)


def _event_pay(result: PeriodResult) -> Decimal:
    return sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("level", "kind", "rate"),
    [
        ("COLLABORATORE_SCOLASTICO", OvertimeKind.WEEKDAY, "13.75"),
        ("COLLABORATORE_SCOLASTICO", OvertimeKind.NIGHT, "15.95"),
        ("COLLABORATORE_SCOLASTICO", OvertimeKind.NIGHT_HOLIDAY, "18.70"),
        ("ASSISTENTE", OvertimeKind.WEEKDAY, "15.95"),
        ("ASSISTENTE", OvertimeKind.NIGHT, "18.15"),
        ("ASSISTENTE", OvertimeKind.NIGHT_HOLIDAY, "20.90"),
        ("FUNZIONARIO_ED_ESPERTO", OvertimeKind.WEEKDAY, "20.35"),
        ("FUNZIONARIO_ED_ESPERTO", OvertimeKind.NIGHT, "22.54"),
        ("FUNZIONARIO_ED_ESPERTO", OvertimeKind.NIGHT_HOLIDAY, "26.95"),
    ],
)
def test_authorized_ata_hours_table_e17(
    level: str, kind: OvertimeKind, rate: str
) -> None:
    """Table E1.7 p. 255: two approved hours cost 2 x the printed area rate."""
    result = run(
        "regular",
        3,
        ccnl=_ID,
        employment={"level_code": level},
        events=(OvertimeEvent(_DAY, Decimal(2), kind=kind),),
    )
    assert _event_pay(result) == Decimal(rate) * 2


@pytest.mark.parametrize(
    ("level", "roles", "shifts", "expected"),
    [
        ("ASSISTENTE", frozenset({"istituzione_educativa"}), 2, "34.10"),
        ("COLLABORATORE_SCOLASTICO", frozenset({"istituzione_educativa"}), 1, "17.05"),
        ("DOCENTE_SECONDARIA", frozenset({"personale_educativo"}), 2, "41.80"),
    ],
)
def test_educational_night_turn_table_e18(
    level: str, roles: frozenset[str], shifts: int, expected: str
) -> None:
    """E1.8 p. 256: ATA 17.05/turn; educational personnel 20.90/turn."""
    result = run(
        "regular",
        3,
        ccnl=_ID,
        employment={"level_code": level, "roles": roles},
        events=(NightShiftEvent(_DAY, hours=Decimal(8), shifts=shifts),),
    )
    assert _event_pay(result) == Decimal(expected)


@pytest.mark.parametrize(
    ("level", "roles", "kind", "expected"),
    [
        (
            "ASSISTENTE",
            frozenset({"istituzione_educativa"}),
            HolidayWorkKind.HOLIDAY,
            "17.05",
        ),
        (
            "ASSISTENTE",
            frozenset({"istituzione_educativa"}),
            HolidayWorkKind.NIGHT_HOLIDAY,
            "34.65",
        ),
        (
            "DOCENTE_SECONDARIA",
            frozenset({"personale_educativo"}),
            HolidayWorkKind.NIGHT_HOLIDAY,
            "41.25",
        ),
        pytest.param(
            "DOCENTE_SECONDARIA",
            frozenset({"personale_educativo"}),
            HolidayWorkKind.HOLIDAY,
            "20.90",
            id="educator-festive",
        ),
    ],
)
def test_educational_festive_turn_table_e18(
    level: str, roles: frozenset[str], kind: HolidayWorkKind, expected: str
) -> None:
    """E1.8 p. 256: festive ATA 17.05, night and festive 34.65/41.25."""
    result = run(
        "regular",
        4,
        ccnl=_ID,
        employment={"level_code": level, "roles": roles},
        events=(
            HolidayWorkEvent(date(2026, 4, 6), hours=Decimal(8), kind=kind, shifts=1),
        ),
    )
    assert _event_pay(result) == Decimal(expected)


def test_ordinary_school_does_not_get_educational_turn() -> None:
    """E1.8 p. 256 reserves the shift indemnity to educational/special schools."""
    with pytest.raises(MissingRuleError, match="only for the roles"):
        run(
            "regular",
            3,
            ccnl=_ID,
            employment={"level_code": "ASSISTENTE", "roles": frozenset()},
            events=(NightShiftEvent(_DAY, hours=Decimal(8)),),
        )


def test_overseas_teaching_uses_the_same_approved_teacher_hours() -> None:
    """Art. 107 p. 97 refers foreign excess to art. 30; E1.6: 38.50/hour."""
    result = run(
        "regular",
        3,
        ccnl=_ID,
        employment={
            "level_code": "DOCENTE_SECONDARIA",
            "roles": frozenset({"scuola_estero"}),
        },
        events=(OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.EXTRA_TEACHING),),
    )
    assert _event_pay(result) == Decimal("77.00")


def test_treatment_incapacity_is_sickness_for_fixed_pay() -> None:
    """Art. 69 cc. 11-12 p. 86: incapacity from therapy follows illness pay.

    Art. 17 c. 8(a) p. 27 (2007) pays the first nine months at 100%.
    February ATA tabellare is EUR 1,514.59, CIA EUR 88.80 (Art. 77
    p. 71); Art. 71 c. 1 D.L. 112/2008 cuts CIA for ten days:
    1,514.59 + 88.80 - 10 x 88.80/30 = 1,573.79.
    """
    assert school_sickness_pay(frozenset(), sick=True) == Decimal("1573.79")


def test_school_sports_project_lump_sum_is_supplied_by_school() -> None:
    """Art. 87 c. 2 p. 77 allows a school project lump sum of EUR 120."""
    result = run(
        "regular",
        3,
        ccnl=_ID,
        employment={"level_code": "DOCENTE_SECONDARIA"},
        events=(BonusEvent(_DAY, Decimal("120.00")),),
    )
    assert _event_pay(result) == Decimal("120.00")
