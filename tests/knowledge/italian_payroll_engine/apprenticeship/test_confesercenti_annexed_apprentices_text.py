"""Terziario Confesercenti, the apprentices of the annexed protocols and art. 70.

Text of 27 February 2026:

- operatori di vendita (pp. 310-311), point 3: first category "1 livello
  inferiore per i primi 18 mesi; livello di inquadramento corrispondente alla
  qualifica finale per 18 mesi", second category "corrispondente alla qualifica
  finale per l'intero periodo"; point 2: "lo stesso trattamento normativo" of
  their protocol; point 5: 36 months;
- consulenza specialistica (pp. 321-322, 330), art. 5: "contratto biennale
  saranno inquadrati durante tutto il periodo di apprendistato al livello 3°",
  "contratto triennale [...] al livello 4° durante i primi 18 mesi [...] ed al
  livello 3° nei successivi 18 mesi", then the second;
- art. 70 (pp. 57-58): 50%, 50%, 65% and 70% of the qualified worker in the
  four years of the first level; two levels below the destination and then one
  in the halves of the alta formazione; one level below for 12 months when the
  contract goes on after the first level.

Paga base of March 2026: II 1,701.04, III 1,453.94, IV 1,257.46, V 1,136.07,
OV1 1,187.00, OV2 994.96; contingenza of IV 524.22, of V 521.94.

An operatore ill from Monday 2 to Friday 6 March loses 5 x 1,717.04 / 26 =
330.20 and the employer pays the whole of it (art. 12 of the protocol); his
permits are 6 hours a month from the first one (art. 6).

First level, IV, 100 hours of work and 28 of training out of 168: 1,257.46 x
(100 x 50% + 28 x 10%) / 168 = 395.20 in the first year; the hours at 65% and
70% give 507.47 and 544.90.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import PayrollEngineError
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    EmploymentPeriod,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("terziario-confesercenti")

_CCNL = "terziario-confesercenti"
_CENT = Decimal("0.01")


def _hired(months: int) -> EmploymentPeriod:
    """Give the employment ``months`` whole months on 1 March 2026.

    Returns:
        The open-ended employment.
    """
    year, month = divmod(2026 * 12 + 2 - months, 12)
    return EmploymentPeriod(date(year, month + 1, 1), None)


def _base(level: str, contract: Apprentice) -> list[Decimal]:
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code=level,
        contract_type=contract,
        employment_period=_hired(contract.months_elapsed),
    )
    return amounts(result, "base_salary")


@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("OV1", 17, "994.96"),
        ("OV1", 18, "1187.00"),
        ("OV2", 17, "994.96"),
        ("OV2", 18, "994.96"),
    ],
    ids=["OV1-17", "OV1-18", "OV2-17", "OV2-18"],
)
def test_the_sales_operators(level: str, months: int, pay: str) -> None:
    """The second category for 18 months, then the first; OV2 throughout."""
    assert _base(level, Apprentice(months)) == [Decimal(pay)]


def test_the_sales_protocol_holds_in_the_illness_and_for_the_permits() -> None:
    """The whole pay from the first day, and 6 hours of permits a month."""
    result = commercio_run(
        SicknessEpisode("w", date(2026, 3, 2), date(2026, 3, 6)),
        ccnl_id=_CCNL,
        level_code="OV1",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(20),
        employment_period=_hired(20),
    )
    (deduction, *paid) = [i.amount for i in result.pay_items if "_evt0_" in i.item_id]
    rol = next(b for b in result.leave_balances if b.bucket.value == "rol")

    assert deduction == sum(paid, Decimal(0)) == Decimal("330.20")
    assert Decimal(rol.accrued).quantize(_CENT) == 6


@pytest.mark.parametrize(
    ("track", "months", "pay"),
    [
        ("consulenza_24_mesi", 0, "1453.94"),
        ("consulenza_24_mesi", 23, "1453.94"),
        ("consulenza_24_mesi", 24, "1701.04"),
        ("standard", 17, "1257.46"),
        ("standard", 18, "1453.94"),
        ("standard", 36, "1701.04"),
    ],
    ids=["2-years-0", "2-years-23", "2-years-24", "3-years-17", "3-years-18", "end"],
)
def test_the_consultants(track: str, months: int, pay: str) -> None:
    """The third level for 24 months, or the fourth and the third for 18 each."""
    contract = Apprentice(months, track=track, suspension_days=())

    assert _base("II", contract) == [Decimal(pay)]


@pytest.mark.parametrize(
    ("level", "months", "pay"),
    [
        ("II", 23, "1257.46"),
        ("II", 24, "1453.94"),
        ("II", 47, "1453.94"),
        ("III", 23, "1136.07"),
        ("III", 24, "1257.46"),
    ],
)
def test_the_long_profiles_of_art_69(level: str, months: int, pay: str) -> None:
    """48 months for the profiles that end at the second and third level."""
    contract = Apprentice(months, track="tabella_b_48_mesi")

    assert _base(level, contract) == [Decimal(pay)]


@pytest.mark.parametrize("level", ["Q", "I", "VII"])
def test_no_apprentice_outside_the_levels_of_art_65(level: str) -> None:
    """The training is for the levels from the second to the sixth."""
    with pytest.raises(PayrollEngineError):
        _base(level, Apprentice(3))


@pytest.mark.parametrize(
    ("months", "pay"),
    [(0, "395.20"), (23, "395.20"), (24, "507.47"), (36, "544.90")],
)
def test_the_first_level(months: int, pay: str) -> None:
    """The hours at school are not paid, those of training at 10%."""
    contract = Apprentice(
        months,
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        hours=DualHours(Decimal(40), Decimal(28), Decimal(100)),
    )

    assert _base("IV", contract) == [Decimal(pay)]


@pytest.mark.parametrize(("months", "pay"), [(11, "1257.46"), (12, "1453.94")])
def test_the_alta_formazione(months: int, pay: str) -> None:
    """Two levels below the second for half of 24 months, then one."""
    contract = Apprentice(
        months,
        programme=ApprenticeshipProgramme.THIRD_LEVEL,
        programme_months=24,
        hours=DualHours(Decimal(0), Decimal(0), Decimal(168)),
    )

    assert _base("II", contract) == [Decimal(pay)]


@pytest.mark.parametrize(
    ("level", "month", "gross"),
    [("V", 6, "1658.01"), ("IV", 7, "1781.68")],
    ids=["within-12-months", "after"],
)
def test_the_twelve_months_after_the_first_level(
    level: str, month: int, gross: str
) -> None:
    """The contract goes on from 1 July 2025: V up to June 2026, then IV."""
    result = commercio_run(
        month=month,
        ccnl_id=_CCNL,
        level_code=level,
        employment_period=EmploymentPeriod(date(2024, 7, 1), None),
    )

    assert result.period_gross == Decimal(gross)
