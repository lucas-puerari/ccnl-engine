"""Railway agreement of 22 May 2025, art. 72 (PDF pp. 120-122): the professional pay.

"Ai lavoratori compete il salario professionale in ragione della funzionalità
produttiva propria delle differenti figure professionali": an amount for every
figure, due in the 13th and the 14th too.  March 2026 pays the minimum of November
2025 (art. 68, p. 117).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from tests.knowledge.italian_payroll_engine.agens_cases import added, notices, run

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")

_MINIMUM = {
    "Q1": "3009.01",  # 2,759.01 and the 250.00 of art. 71
    "Q2": "2554.11",  # 2,424.11 and the 130.00 of art. 71
    "B1": "2232.73",
    "C2": "2025.40",
    "D3": "1897.82",
    "E3": "1754.29",
    "F2": "1594.81",
}

#: Level, figure and monthly amount of the table, pp. 121-122.
_TABLE = """
Q1 complex_unit_manager 364.02
Q1 senior_professional 329.02
Q1 company_protection_coordinator 329.02
Q1 ship_master 364.02
Q1 chief_engineer 329.02
Q2 line_manager 301.10
Q2 professional 279.10
Q2 company_protection_controller 279.10
Q2 health_professional 279.10
Q2 ship_first_officer 279.10
B1 infrastructure_technical_chief 111.40
B1 infrastructure_technical_chief_workshops 175.94
B1 infrastructure_technical_chief_ferries 162.94
B1 rolling_stock_technical_chief 175.94
B1 station_master 166.20
B1 train_driver 208.96
B1 administrative_specialist 104.02
B1 train_manager 142.54
B1 commercial_specialist 137.22
B1 company_protection_specialist 104.02
B1 terminal_operator_three_b 175.94
B1 terminal_operator_b 162.94
B1 medical_assistant 104.02
B1 health_technician_specialist 104.02
B1 ship_officer 167.85
B1 ship_petty_officer 144.61
C2 infrastructure_maintenance_technician 89.25
C2 infrastructure_maintenance_technician_workshops 125.48
C2 infrastructure_maintenance_technician_ferries 112.48
C2 rolling_stock_technician 125.48
C2 traffic_technician 123.07
C2 traction_technician 131.49
C2 train_inspection_technician 125.48
C2 shunting_technician 131.49
C2 multi_skilled_train_technician 141.49
C2 company_protection_technician 74.79
C2 office_technician 74.79
C2 commercial_technician 77.89
C2 logistics_technician 64.00
C2 health_technician 74.79
C2 terminal_operator_three_c 125.48
C2 terminal_operator_c 112.48
C2 ship_technician 139.44
C2 deck_hand 129.11
D3 infrastructure_maintenance_operator 79.08
D3 infrastructure_maintenance_operator_workshops 104.21
D3 infrastructure_maintenance_operator_ferries 91.21
D3 rolling_stock_operator 104.21
D3 traffic_operator 107.73
D3 auxiliary_team_leader 68.64
D3 support_operator 69.94
D3 commercial_operator 86.25
D3 logistics_operator 55.00
D3 on_board_service_leader 55.00
D3 site_coordinator 79.08
D3 crane_operator 86.25
D3 mechanic 91.21
D3 health_operator 69.94
D3 seaman 129.11
E3 traffic_auxiliary 80.57
E3 infrastructure_shunting_auxiliary 64.00
E3 rolling_stock_shunting_auxiliary 78.07
E3 workshops_auxiliary 78.07
E3 ferries_auxiliary 65.07
E3 office_auxiliary 56.66
E3 qualified_logistics_operator 22.00
E3 catering_operator 22.00
E3 on_board_attendant 42.00
E3 multi_skilled_siding_operator 56.66
E3 cleaning_operator 64.00
E3 ship_attendant 129.11
F2 labourer 38.73
F2 logistics_attendant 15.00
F2 ship_boy 129.11
"""


@pytest.mark.parametrize("row", _TABLE.split("\n")[1:-1])
def test_the_amount_of_each_figure(row: str) -> None:
    """The table of art. 72: the amount of the figure on top of the minimum."""
    level, figure, amount = row.split()

    result = run(level, 3, roles={figure})

    assert result.period_gross == Decimal(_MINIMUM[level]) + Decimal(amount)


@pytest.mark.parametrize(
    ("level", "gross"),
    [
        ("Q1", "3338.03"),
        ("Q2", "2833.21"),
        ("B1", "2336.75"),
        ("C2", "2089.40"),
        ("D3", "1952.82"),
        ("E3", "1776.29"),
        ("F2", "1609.81"),
    ],
)
def test_a_figure_not_stated_is_paid_the_lowest_of_the_level(
    level: str, gross: str
) -> None:
    """Every figure has an amount: the lowest is due, and a notice says so.

    329.02, 279.10, 104.02, 64.00, 55.00, 22.00 and 15.00 on top of the minimum.
    """
    result = run(level, 3, roles=None)

    assert result.period_gross == Decimal(gross)
    assert "uncommon_role_unstated" in notices(result)


def test_the_level_with_one_amount_asks_nothing() -> None:
    """Level A: 212.52 for its three figures, 2,344.37 + 212.52 = 2,556.89."""
    result = run("A", 3, roles=None)

    assert result.period_gross == Decimal("2556.89")
    assert not [i for i in result.issues if "SALARIO_PROFESSIONALE" in i.message]


def test_the_extra_months_hold_it() -> None:
    """Art. 72, p. 120: "utile ai fini della determinazione della 13a e 14a".

    A train driver B1 in December 2026: 2,286.99 + 208.96 = 2,495.95.
    """
    result = run("B1", 12, kind="thirteenth", roles={"train_driver"})

    assert result.period_gross == Decimal("2495.95")


def test_an_hour_of_overtime_holds_it() -> None:
    """Art. 74 points 1 and 2 d (p. 123): 2,495.95 / 160 x 1.18 = 18.41."""
    hour = OvertimeEvent(date(2026, 9, 8), hours=Decimal(1))

    assert added("B1", events=(hour,), roles={"train_driver"}) == Decimal("18.41")


@pytest.mark.parametrize(
    ("level", "figure", "months", "gross"),
    [
        ("C2", "rolling_stock_technician", 6, "2167.43"),
        ("C2", "rolling_stock_technician", 30, "2200.10"),
        ("B3", "train_driver", 6, "2316.26"),
        ("D3", "traffic_operator", 6, "2018.99"),
    ],
)
def test_an_apprentice_has_the_pay_of_the_figure_to_reach(
    level: str, figure: str, months: int, gross: str
) -> None:
    """Art. 21 point 8 (p. 31): "la figura professionale da conseguire".

    Months 1-24 at the top of the group below: D1 2,041.95 + 125.48, C1
    2,107.30 + 208.96, E1 1,911.26 + 107.73; then C2 2,074.62 + 125.48.
    """
    year, month = divmod(2026 * 12 + 8 - months, 12)
    hired = date(year, month + 1, 1)
    track = f"professional_standard_{level.lower()}"

    result = run(
        level,
        roles={figure},
        worker={
            "contract_type": Apprentice(months_elapsed=months, track=track),
            "employment_period": EmploymentPeriod(hired),
        },
    )

    assert result.period_gross == Decimal(gross)
