"""School direction, local assignments, reinstatement and ATA steps in signed texts."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    march_run,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"


def event_amount(result: PeriodResult) -> Decimal:
    """Sum the caller award in a March payroll.

    Returns:
        The event pay for this run.
    """
    return sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_evt0")),
        Decimal(0),
    )


def test_direction_fixed_replaces_cia() -> None:
    """Art. 56 p. 73; 2025 A4 p. 50: 3031.90/12 = 252.66, not CIA too."""
    result = march_run(
        _ID,
        "FUNZIONARIO_ED_ESPERTO",
        WorkerCategory.QUADRO,
        roles=frozenset({"dsga"}),
    )
    assert [
        x.quantize(Decimal("0.01")) for x in amounts(result, "allowance_DSGA_FIXED_")
    ] == [Decimal("252.66")]
    assert amounts(result, "allowance_CIA_") == []


def test_school_variable_minimum_and_interim_award() -> None:
    """Art. 56 p. 73, C p. 214: ordinary school 650 + 20 x 30 = 1250/year.

    The school fund pays 1250/12 = 104.17 in March. Art. 57 c. 5
    p. 75: interim direction at a second identical school adds 100% of
    its 3031.90/12 fixed and 1250/12 variable: 252.66 + 104.17 = 356.83.
    """
    ordinary = march_run(
        _ID,
        "FUNZIONARIO_ED_ESPERTO",
        WorkerCategory.QUADRO,
        BonusEvent(date(2026, 3, 10), Decimal("104.17")),
        roles=frozenset({"dsga"}),
    )
    interim = march_run(
        _ID,
        "FUNZIONARIO_ED_ESPERTO",
        WorkerCategory.QUADRO,
        BonusEvent(date(2026, 3, 10), Decimal("356.83")),
        roles=frozenset({"dsga"}),
    )
    assert event_amount(ordinary) == Decimal("104.17")
    assert event_amount(interim) == Decimal("356.83")
    assert [
        x.quantize(Decimal("0.01")) for x in amounts(interim, "allowance_DSGA_FIXED_")
    ] == [Decimal("252.66")]


def test_school_type_and_staff_parameters_from_school_fund() -> None:
    """C p. 214: an agricultural school with 20 staff gets (1220 + 600)/12.

    The approved March share is EUR 151.67; unlike the ordinary school's
    104.17, this amount includes the school's agricultural parameter.
    """
    result = march_run(
        _ID,
        "FUNZIONARIO_ED_ESPERTO",
        WorkerCategory.QUADRO,
        BonusEvent(date(2026, 3, 10), Decimal("151.67")),
        roles=frozenset({"dsga"}),
    )
    assert event_amount(result) == Decimal("151.67")


def test_full_month_dsga_replacement_instead_of_cia() -> None:
    """Art. 57 c. 2 p. 74: full served month, 3031.90/12 + 1250/12.

    The school certifies the served days and the fund's variable share.
    The dsga role selects the fixed allowance and removes the ATA CIA.
    """
    result = march_run(
        _ID,
        "FUNZIONARIO_ED_ESPERTO",
        WorkerCategory.QUADRO,
        BonusEvent(date(2026, 3, 10), Decimal("104.17")),
        roles=frozenset({"dsga"}),
    )
    assert [
        x.quantize(Decimal("0.01")) for x in amounts(result, "allowance_DSGA_FIXED_")
    ] == [Decimal("252.66")]
    assert amounts(result, "allowance_CIA_") == []
    assert event_amount(result) == Decimal("104.17")


@pytest.mark.parametrize(
    ("level", "category", "award"),
    [
        ("ASSISTENTE", WorkerCategory.IMPIEGATO, "75.00"),
        ("DOCENTE_SECONDARIA", WorkerCategory.IMPIEGATO, "90.00"),
    ],
)
def test_local_extra_tasks_and_deputy_awards(
    level: str, category: WorkerCategory, award: str
) -> None:
    """2007 Art. 47 p. 50 and Art. 34 p. 41: school sets EUR 75/90.

    The first is an assigned ATA task, the second is a deputy teacher;
    their amounts are decided by the school's integrative bargaining.
    """
    result = march_run(
        _ID, level, category, BonusEvent(date(2026, 3, 10), Decimal(award))
    )
    assert event_amount(result) == Decimal(award)


def test_precautionary_reinstatement_net_of_prior_allowance() -> None:
    """2007 Art. 97 c. 8 p. 89: March assistant salary 20260/12 = 1688.33.

    The employer paid EUR 844.17 during the suspended month; the
    reinstatement arrears are 1688.33 - 844.17 = 844.16, not 1688.33.
    No special-duty or overtime payment is added.
    """
    result = commercio_run(
        ArrearsEvent(
            date(2026, 3, 10), Decimal("844.16"), reference_period=PeriodId(2026, 2)
        ),
        ccnl_id=_ID,
        level_code="ASSISTENTE",
        employment_period=EmploymentPeriod(date(2018, 1, 1)),
    )
    assert event_amount(result) == Decimal("844.16")


def test_ata_ninth_year_step_2026() -> None:
    """Art. 51 p. 69 and 2027 A2 p. 15: 19739.05/12 = 1644.92.

    A collaborator hired 1 January 2017 is in the 9-14 band in March
    2026. The 0-8 rate is 18175.08/12 = 1514.59; difference 130.33.
    """
    result = commercio_run(
        ccnl_id=_ID,
        level_code="COLLABORATORE_SCOLASTICO",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2017, 1, 1)),
    )
    assert amounts(result, "base_salary") == [Decimal("1514.59")]
    assert amounts(result, "seniority_") == [Decimal("130.33")]
    assert sum(amounts(result, "base_salary") + amounts(result, "seniority_")) == (
        Decimal("1644.92")
    )
