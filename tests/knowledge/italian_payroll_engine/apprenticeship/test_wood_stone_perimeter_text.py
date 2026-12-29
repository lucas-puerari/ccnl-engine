"""2018 renewal art. 56, PDF pp. 5-8: training end and net ceiling."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.completion import training_end
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def _base(level: str, category: WorkerCategory, apprentice: Apprentice) -> Decimal:
    """Return the monthly table component of an apprentice's pay.

    Returns:
        The monthly base salary in euros.
    """
    result = march_run(_ID, level, category, contract=apprentice)
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("base_salary")
        ),
        Decimal(0),
    )


def test_group_limits_are_reflected_in_the_training_tracks() -> None:
    """Art. 56(6), p. 5: 60 months for group two, 30 for group three."""
    assert _base(
        "D", WorkerCategory.OPERAIO, Apprentice(59, track="gruppo_2_legno")
    ) == Decimal("1557.72")
    assert _base(
        "E", WorkerCategory.OPERAIO, Apprentice(29, track="gruppo_3_legno")
    ) == Decimal("1475.18")
    ccnl = load_ccnl(_ID)
    levels = {level.code: level for level in ccnl.levels}
    assert training_end(
        ccnl,
        levels["D"],
        Apprentice(60, track="gruppo_2_legno", suspension_days=()),
        date(2021, 3, 1),
    ) == date(2026, 2, 28)
    assert training_end(
        ccnl,
        levels["E"],
        Apprentice(30, track="gruppo_3_legno", suspension_days=()),
        date(2023, 9, 1),
    ) == date(2026, 2, 28)


def test_office_term_and_relevant_certificate_change_completion_pay() -> None:
    """Art. 56(6), p. 5: 36 months for office work, less six for a relevant title."""
    trainee = Apprentice(30, track="gruppo_3_legno_impiegati")
    assert _base("E", WorkerCategory.IMPIEGATO, trainee) == Decimal("1475.18")
    qualified = Apprentice(
        36, track="gruppo_3_legno_impiegati", training_ends_on=date(2026, 2, 28)
    )
    assert _base("E", WorkerCategory.IMPIEGATO, qualified) == Decimal("1496.18")
    ccnl = load_ccnl(_ID)
    level = next(level for level in ccnl.levels if level.code == "E")
    assert training_end(
        ccnl,
        level,
        Apprentice(36, track="gruppo_3_legno_impiegati", suspension_days=()),
        date(2023, 3, 1),
    ) == date(2026, 2, 28)


def test_relevant_title_shortens_the_office_term() -> None:
    """Art. 56(6), p. 5: a relevant title ends training at month thirty."""
    trainee = Apprentice(30, track="gruppo_3_legno_impiegati")
    qualified = Apprentice(
        30, track="gruppo_3_legno_impiegati", training_ends_on=date(2026, 2, 28)
    )
    assert _base("E", WorkerCategory.IMPIEGATO, trainee) == Decimal("1475.18")
    assert _base("E", WorkerCategory.IMPIEGATO, qualified) == Decimal("1496.18")


def test_additional_year_ends_on_the_employer_stated_date() -> None:
    """Art. 56(8), p. 7: only an equally long prior qualification adds a year.

    The employer states all 60 earlier qualification months plus eleven in
    Apprentice.months_elapsed; the extra year does not restart at 70%.
    """
    final_month = Apprentice(
        71, track="gruppo_2_legno", training_ends_on=date(2026, 3, 31)
    )
    # The months already served reach the final 100% band, 1639.71, that the
    # net-pay ceiling of Art. 56(8) p. 6 brings to 1590.05.
    assert _base("D", WorkerCategory.OPERAIO, final_month) == Decimal("1590.05")
    finished = Apprentice(
        72, track="gruppo_2_legno", training_ends_on=date(2026, 2, 28)
    )
    assert _base("D", WorkerCategory.OPERAIO, finished) == Decimal("1579.87")


def test_net_ceiling_applies_after_training() -> None:
    """Art. 56(8), p. 6: qualified pay cannot exceed the peer's contributory net."""
    finished = Apprentice(
        36, track="gruppo_2_legno", training_ends_on=date(2026, 2, 28)
    )
    assert _base("D", WorkerCategory.OPERAIO, finished) == Decimal("1579.87")
