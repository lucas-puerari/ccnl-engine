"""AFAM 2005 Art. 11(9) p. 11 and Art. 15(2) p. 15.

Assistant March 2026: 1,698.52 tabellare plus 126.98 CIA (2025-2027
Table D2 p. 32 and 2022-2024 Table D6 p. 65). Certified therapy or
recognized service cause retains both; six ordinary days lose CIA.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("afam-aran")


def _net(episode: SicknessEpisode) -> Decimal:
    result = commercio_run(
        episode,
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    sick = sum(
        (i.amount for i in result.pay_items if i.kind == "sickness_item"), Decimal(0)
    )
    cut = sum(
        (i.amount for i in result.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )
    return Decimal("1825.50") + sick - cut


@pytest.mark.parametrize("cause", ["ordinary", "therapy", "service"])
def test_ordinary_and_protected_sickness(cause: str) -> None:
    """The employer identifies certified therapy or recognized service cause."""
    first, last = date(2026, 3, 2), date(2026, 3, 7)
    episode = SicknessEpisode(
        cause,
        first,
        last,
        service_cause=True if cause == "service" else None,
        excluded_comporto_days=(
            tuple(date(2026, 3, d) for d in range(2, 8)) if cause == "therapy" else None
        ),
    )
    expected = Decimal("1825.50") if cause != "ordinary" else Decimal("1800.10")
    assert _net(episode) == expected


@pytest.mark.parametrize(
    ("level", "role", "days", "expected"),
    [
        ("FUNZIONARIO", "accompagnatore", (2, 13), "2187.06"),
        ("FUNZIONARIO", "tecnico_laboratorio", (2, 13), "2187.06"),
        ("FUNZIONARIO", "accompagnatore", (1, 30), "1959.58"),
        ("FUNZIONARIO", "tecnico_laboratorio", (1, 30), "1959.58"),
        ("DOCENTE_PRIMA_FASCIA", "teacher_director", (1, 30), "2716.45"),
    ],
)
def test_role_allowances_in_ordinary_illness(
    level: str, role: str, days: tuple[int, int], expected: str
) -> None:
    """2005 art. 11(8)(a) p. 11: fixed accessories return in short illnesses.

    - Accompanist or technician: 1,959.58 + CIA 126.98 + 214.24 of the
      professional allowance (2024 art. 177 p. 206, "natura accessoria").
      2-13 March, ten working days: the first ten days lose a third of
      341.22, 113.74; 2,300.80 - 113.74 = 2,187.06.  1-30 March, over
      fifteen working days: the table pay alone, 1,959.58.
    - Teacher director: the RPD of 231.28 is out.  The direction allowance
      is accessory (2005 art. 64 p. 52) and loses the first ten days, then
      follows the salary (1999 CCNI art. 33 c. 6, GU p. 30): 2,523.41
      + 289.56 x 20/30 = 2,716.45.
    """
    result = commercio_run(
        SicknessEpisode("role", date(2026, 3, days[0]), date(2026, 3, days[1])),
        ccnl_id="afam-aran",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({role}),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    fixed, cut, sick = (
        sum((i.amount for i in result.pay_items if i.kind in kinds), Decimal(0))
        for kinds in (
            ("base_salary_earning", "fixed_allowance_earning"),
            ("absence_deduction",),
            ("sickness_item",),
        )
    )
    assert fixed - cut + sick == Decimal(expected)
