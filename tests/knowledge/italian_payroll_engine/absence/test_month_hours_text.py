"""An unpaid absence over the working hours of the month, in four CCNLs.

- Gomma e plastica, CNEL 138012, art. 20 (p. 46), c. 8: "Le quote relative
  alle ore normali non lavorate [...] saranno calcolate applicando al suddetto
  numero di ore il coefficiente risultante dal seguente rapporto [...] 173 /
  ore lavorative del mese".  The hour of art. 18 is the month over 173, so the
  173 go and the month is divided by its hours.
- Lavanderie industriali 2023, art. 73 (PDF p. 106), Calzaturiero 2024, art. 44
  (PDF p. 96), Tessile SMI 2022, art. 45 (PDF p. 67): "Per procedere alle
  detrazioni si opererà secondo la seguente formula: retribuzione mensile / ore
  lavorative del mese".

Each counts the hours "come se non ci fossero assenze di alcun genere
(malattia, ferie, festività, ecc.)".  July 2026 has 23 Mondays to Fridays,
February 20, June 22 with the holiday of the 2nd.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_DAY = (date(2026, 7, 1), date(2026, 7, 1), 1)
_MONTH_BUT_A_DAY = (date(2026, 7, 1), date(2026, 7, 30), 22)
_WEEK = (date(2026, 2, 2), date(2026, 2, 6), 5)
_IDS = ["a day of July", "all July but a day", "a week of February"]


def _paid_and_deducted(
    ccnl_id: str, level: str, absence: tuple[date, date, int]
) -> tuple[Decimal, Decimal]:
    """Return the pay of the month and what the absence takes from it.

    Returns:
        The gross pay, and the amount of the ``absence`` decision.
    """
    first, last, days = absence
    event = AbsenceEvent(
        first,
        Decimal(8 * days),
        end_date=last,
        working_days=days,
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = regular_period(
        ccnl_id=ccnl_id,
        level_code=level,
        year=first.year,
        month=first.month,
        events=(event,),
    )
    (decision,) = (d for d in result.decisions if d.capability == "absence")
    assert decision.amount is not None
    return result.period_gross, -decision.amount


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
@pytest.mark.parametrize(
    ("absence", "amount"),
    [
        (_DAY, "87.87"),
        (_MONTH_BUT_A_DAY, "1933.25"),
        (_WEEK, "505.28"),
        ((date(2026, 6, 1), date(2026, 6, 5), 4), "367.48"),
    ],
    ids=[*_IDS, "the week of 2 June"],
)
def test_gomma_plastica(absence: tuple[date, date, int], amount: str) -> None:
    """F: table p. 1 2,021.12 + Annex 1 p. 99 37 = 2,058.12.

    Art. 20 c. 8 (p. 46): deductions use working hours of the month;
    their own hourly base excludes the substitute, unlike monthly gross pay.
    """
    assert Decimal("2021.12") + Decimal("37.00") == Decimal("2058.12")
    assert _paid_and_deducted(
        "gomma-plastica-federazione-gomma-plastica", "F", absence
    ) == (Decimal("2058.12"), Decimal(amount))


@pytest.mark.census("lavanderie-industriali-assosistema")
@pytest.mark.parametrize(
    ("absence", "pay", "amount"),
    [
        (_DAY, "1957.30", "85.10"),
        (_MONTH_BUT_A_DAY, "1957.30", "1872.20"),
        (_WEEK, "1907.30", "476.83"),
    ],
    ids=_IDS,
)
def test_lavanderie(absence: tuple[date, date, int], pay: str, amount: str) -> None:
    """Level B1: 1,957.30 x 1/23 and x 22/23, 1,907.30 x 5/20."""
    assert _paid_and_deducted("lavanderie-industriali-assosistema", "B1", absence) == (
        Decimal(pay),
        Decimal(amount),
    )


@pytest.mark.census("calzaturiero-assocalzaturifici")
@pytest.mark.parametrize(
    ("absence", "amount"),
    [(_DAY, "80.17"), (_MONTH_BUT_A_DAY, "1763.78"), (_WEEK, "460.99")],
    ids=_IDS,
)
def test_calzaturiero(absence: tuple[date, date, int], amount: str) -> None:
    """Level 3, 1,843.95: x 1/23, x 22/23 and x 5/20."""
    assert _paid_and_deducted("calzaturiero-assocalzaturifici", "3", absence) == (
        Decimal("1843.95"),
        Decimal(amount),
    )


@pytest.mark.census("tessile-smi")
@pytest.mark.parametrize(
    ("absence", "amount"),
    [(_DAY, "80.57"), (_MONTH_BUT_A_DAY, "1772.60"), (_WEEK, "463.29")],
    ids=_IDS,
)
def test_tessile_smi(absence: tuple[date, date, int], amount: str) -> None:
    """Level 3, 1,853.17: x 1/23, x 22/23 and x 5/20."""
    assert _paid_and_deducted("tessile-smi", "3", absence) == (
        Decimal("1853.17"),
        Decimal(amount),
    )


def _hired_on_16_july(ccnl_id: str, level: str) -> Decimal:
    """Return the gross pay of July 2026 for a worker hired on the 16th.

    Returns:
        The gross pay of the month.
    """
    hired = date(2026, 7, 16)
    return regular_period(
        year=2026,
        month=7,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level,
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            contract_type=Permanent(),
            roles=frozenset(),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
    ).period_gross


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_gomma_plastica_part_of_a_month() -> None:
    """Art. 20 c. 7 b) (p. 46): (2,021.12 + 37) x 12/23 = 1,073.80.

    Annex 1 p. 99 supplies the 37; c. 10 preserves the 40-hour week.
    """
    assert _hired_on_16_july(
        "gomma-plastica-federazione-gomma-plastica", "F"
    ) == Decimal("1073.80")


@pytest.mark.parametrize(
    ("ccnl_id", "level", "amount"),
    [
        ("lavanderie-industriali-assosistema", "B1", "1021.20"),
        ("calzaturiero-assocalzaturifici", "3", "962.06"),
        ("tessile-smi", "3", "966.87"),
    ],
)
def test_part_of_a_month(ccnl_id: str, level: str, amount: str) -> None:
    """12 of the 23 weekdays of 1,957.30, 1,843.95 and 1,853.17."""
    assert _hired_on_16_july(ccnl_id, level) == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "february", "july"),
    [
        ("gomma-plastica-federazione-gomma-plastica", "F", "25.26", "21.97"),
        ("lavanderie-industriali-assosistema", "B1", "23.84", "21.28"),
        ("calzaturiero-assocalzaturifici", "3", "23.64", "20.56"),
        ("tessile-smi", "3", "23.16", "20.14"),
        ("concia-unic", "D1", "27.20", "23.65"),
        ("pelli-cuoio-industria-assopellettieri", "4", "25.00", "21.74"),
        ("tessile-pmi-uniontessile", "4", "24.53", "21.33"),
    ],
)
def test_two_hours_late(ccnl_id: str, level: str, february: str, july: str) -> None:
    """Two hours over 20 or 23 weekdays of 8 hours, 7.8 in Calzaturiero.

    Gomma: 2,021.12 x 2 / 160 = 25.26 and x 2 / 184 = 21.97.  Calzaturiero,
    "39 ore settimanali" (art. 29 A): 1,843.95 x 2 / 156 = 23.64 and
    x 2 / 179.4 = 20.56.
    """
    for month, amount in ((2, february), (7, july)):
        result = regular_period(
            ccnl_id=ccnl_id,
            level_code=level,
            month=month,
            events=(AbsenceEvent(date(2026, month, 2), Decimal(2)),),
        )
        assert result.unpaid_absence_deduction == Decimal(amount)
