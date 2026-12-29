"""2018 signed renewal, new Art. 56(8), PDF pp. 6-7.

Each semester pays the table salary of the destination level times its
percentage. March 2026 table (2024 signed tables, pp. 4, 6): wood D
1,639.71 and E 1,552.82; stone 5 1,718.71 and 6 1,639.64.
The wood and stone scales are separate despite matching percentages.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    march_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def _base(level: str, months: int, track: str, category: WorkerCategory) -> Decimal:
    run = march_run(_ID, level, category, contract=Apprentice(months, track=track))
    return sum(
        (
            item.amount
            for item in run.pay_items
            if item.item_id.startswith("base_salary")
        ),
        Decimal(0),
    )


def test_wood_operai_semesters() -> None:
    """Art. 56, p. 6: group 2 starts at 70%, then 75%, then 88%."""
    assert _base("D", 0, "gruppo_2_legno", WorkerCategory.OPERAIO) == Decimal("1147.80")
    assert _base("D", 12, "gruppo_2_legno", WorkerCategory.OPERAIO) == Decimal(
        "1229.78"
    )


def test_wood_impiegati_semesters() -> None:
    """Art. 56, p. 6: group 3's last semester stays at 95%."""
    assert _base(
        "E", 30, "gruppo_3_legno_impiegati", WorkerCategory.IMPIEGATO
    ) == Decimal("1475.18")


def test_wood_office_group_one_final_year() -> None:
    """2018 Art. 56(8), p. 7: wood office group 1 ends at 80% of B."""
    assert _base(
        "B", 24, "gruppo_1_legno_impiegati", WorkerCategory.IMPIEGATO
    ) == Decimal("1520.52")  # 1900.65 * 0.80


def test_wood_manual_group_three_all_five_bands() -> None:
    """2018 Art. 56(8), p. 6: five six-month wood manual E bands."""
    for month, expected in (
        (0, "1086.97"),
        (6, "1164.62"),
        (12, "1242.26"),
        (18, "1397.54"),
        (24, "1475.18"),
    ):
        assert _base("E", month, "gruppo_3_legno", WorkerCategory.OPERAIO) == Decimal(
            expected
        )


def test_qualified_or_pmi_completion_changes_pay_not_elapsed_semester() -> None:
    """2018 art. 56(5)-(8), pp. 5-7: earlier completion ends reduced pay."""
    # Relevant qualification: six months off the group-3 36-month term.
    assert _base(
        "E", 30, "gruppo_3_legno_impiegati", WorkerCategory.IMPIEGATO
    ) == Decimal("1475.18")
    qualified = march_run(_ID, "E", WorkerCategory.IMPIEGATO)
    assert sum(
        (i.amount for i in qualified.pay_items if i.item_id.startswith("base_salary")),
        Decimal(0),
    ) == Decimal("1552.82")  # +77.64 when the caller records completion
    # PMI: the 60-month group-2 term ends no later than month 36, for pay too.
    assert _base("D", 36, "gruppo_2_legno", WorkerCategory.OPERAIO) == Decimal(
        "1475.74"
    )
    completed = march_run(_ID, "D", WorkerCategory.OPERAIO)
    assert sum(
        (i.amount for i in completed.pay_items if i.item_id.startswith("base_salary")),
        Decimal(0),
    ) == Decimal("1639.71")  # +163.97 on artisan comparison base; PMI table differs


def test_pmi_apprenticeship_ends_at_36_months_for_both_materials() -> None:
    """Art. 56(6), 2018 p. 5: caller records completion at month 36.

    At month 36 the craft group-2 track receives 90% of the PMI minimum; after the
    three-year maximum it receives the whole PMI minimum, not craft pay.
    """
    for level, sector, track, minimum, apprentice_pay in (
        ("D", "legno_pmi", "gruppo_2_legno", "1650.71", "1485.64"),
        ("5", "lapidei_pmi", "gruppo_2_lapidei", "1729.71", "1556.74"),
    ):
        employer = EmployerProfile(headcount=Headcount(20), subsector=sector)
        before = commercio_run(
            employer=employer,
            ccnl_id=_ID,
            level_code=level,
            category=WorkerCategory.OPERAIO,
            contract_type=Apprentice(36, track=track),
        )
        after = commercio_run(
            employer=employer,
            ccnl_id=_ID,
            level_code=level,
            category=WorkerCategory.OPERAIO,
        )
        assert amounts(before, "base_salary") == [Decimal(apprentice_pay)]
        assert amounts(after, "base_salary") == [Decimal(minimum)]


def test_stone_operai_semesters() -> None:
    """Art. 56, p. 6: stone group 2 starts at 70%."""
    assert _base("5", 0, "gruppo_2_lapidei", WorkerCategory.OPERAIO) == Decimal(
        "1203.10"
    )


def test_stone_manual_group_two_final_two_semesters() -> None:
    """2018 Art. 56(8), p. 6: stone manual 5 ends with two 95% semesters."""
    for month in (48, 54):
        assert _base("5", month, "gruppo_2_lapidei", WorkerCategory.OPERAIO) == Decimal(
            "1632.77"
        )  # 1718.71 * 0.95


def test_stone_office_group_one_later_years() -> None:
    """2018 Art. 56(8), p. 7: stone office 3 pays 73%, then 80%."""
    assert _base(
        "3", 12, "gruppo_1_lapidei_impiegati", WorkerCategory.IMPIEGATO
    ) == Decimal("1390.22")  # 1904.41 * 0.73
    assert _base(
        "3", 24, "gruppo_1_lapidei_impiegati", WorkerCategory.IMPIEGATO
    ) == Decimal("1523.53")  # 1904.41 * 0.80


def test_stone_impiegati_semesters() -> None:
    """Art. 56, p. 7: stone group 3 reaches 95% in the last semester."""
    assert _base(
        "6", 30, "gruppo_3_lapidei_impiegati", WorkerCategory.IMPIEGATO
    ) == Decimal("1557.66")
