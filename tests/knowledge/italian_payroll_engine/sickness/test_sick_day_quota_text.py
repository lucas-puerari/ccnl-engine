"""The day of a sickness or an injury where only the unworked hour has a clause.

Gomma e plastica (CNEL 138012, art. 20 cc. 8-9), Lavanderie industriali (2023,
art. 73), Calzaturiero (2024, art. 44) and Tessile SMI (2022, art. 45) divide
the month by its working hours for the hours not worked.  Their sickness and
injury clauses (Gomma arts. 38-39, Lavanderie arts. 85, 112 and 122,
Calzaturiero arts. 55, 85, 97 and 107, Tessile arts. 61, 94 and 101) set what
the worker gets and no daily quota: the sick day stays 1/26 of the month,
Mondays to Saturdays, as declared in the sickness rules.

The same holds for Concia (2021, art. 60: the 1/25 of art. 50 is "esclusivamente"
for a holiday on a Sunday) and Tessile PMI (2013, art. 63 and art. 14 operai).
Two texts say more:

- Pelli (2023, PDF p. 116, letter F): "le detrazioni dalla retribuzione mensile
  di fatto sono determinate, in quota oraria, da malattia e infortunio [...]
  retribuzione mensile diviso per ore lavorative del mese".
- Chimica PMI (2010, art. 24, PDF p. 160): "La retribuzione giornaliera si
  ottiene dividendo la retribuzione mensile per 25".

2 to 6 February 2026 are five of those days.  The day of an injury is paid by
the employer, so an injury of the 2nd takes the other four.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_GOMMA = "gomma-plastica-federazione-gomma-plastica"
_LAVANDERIE = "lavanderie-industriali-assosistema"
_CALZATURIERO = "calzaturiero-assocalzaturifici"
_MONDAY, _FRIDAY = date(2026, 2, 2), date(2026, 2, 6)
_HIRED, _MONTH_END = date(2026, 7, 16), date(2026, 7, 31)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "sick", "injured"),
    [
        (_GOMMA, "F", "395.80", "316.63"),
        (_LAVANDERIE, "B1", "366.79", "293.43"),
        (_CALZATURIERO, "3", "354.61", "283.68"),
        ("tessile-smi", "3", "356.38", "285.10"),
    ],
)
def test_a_week_is_deducted_in_twenty_sixths(
    ccnl_id: str, level: str, sick: str, injured: str
) -> None:
    """2,058.12, 1,907.30, 1,843.95 and 1,853.17: x 5/26 and x 4/26.

    Gomma adds the 37.00 of Annex 1 to 2,021.12, rounded apart: 388.68 + 7.12.
    """
    _assert_deducted(ccnl_id, level, sick, injured)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "sick", "injured"),
    [
        ("concia-unic", "D1", "418.46", "334.77"),
        ("tessile-pmi-uniontessile", "4", "377.42", "301.93"),
        ("pelli-cuoio-industria-assopellettieri", "4", "500.07", "400.05"),
        ("chimica-affini-pmi-unionchimica", "C", "406.67", "325.34"),
    ],
)
def test_a_week_is_deducted_as_the_text_of_the_ccnl_says(
    ccnl_id: str, level: str, sick: str, injured: str
) -> None:
    """Concia and Tessile PMI in 26ths, Pelli in 20ths, Chimica PMI in 25ths.

    2,175.99 and 1,962.56 x 5/26 and x 4/26, 2,000.26 x 5/20 and x 4/20,
    2,033.35 x 5/25 and x 4/25; each element is rounded, a cent at most.
    """
    _assert_deducted(ccnl_id, level, sick, injured)


def _assert_deducted(ccnl_id: str, level: str, sick: str, injured: str) -> None:
    """Check what the week takes off, for a sickness and for an injury."""
    for event, amount in (
        (SicknessEpisode("s", _MONDAY, _FRIDAY), sick),
        (WorkInjuryEvent(_MONDAY, _FRIDAY), injured),
    ):
        result = regular_period(
            ccnl_id=ccnl_id, level_code=level, year=2026, month=2, events=(event,)
        )
        assert result.unpaid_absence_deduction == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "pay", "week"),
    [
        (_GOMMA, "F", "1073.80", "447.41"),
        (_LAVANDERIE, "B1", "1021.20", "425.50"),
        (_CALZATURIERO, "3", "962.06", "400.86"),
        ("tessile-smi", "3", "966.87", "402.86"),
    ],
)
def test_part_of_a_month_keeps_its_working_days(
    ccnl_id: str, level: str, pay: str, week: str
) -> None:
    """Hired on 16 July 2026: 12 of the 23 weekdays of the month are paid.

    Sick for all of them, the worker is deducted the same 12/23 and no more
    (14/26 would pass the pay); sick from the 20th to the 24th, 5/23 of
    2,058.12, 1,957.30, 1,843.95 and 1,853.17.
    """
    employment = Employment(
        ccnl_id=ccnl_id,
        level_code=level,
        employment_period=EmploymentPeriod(_HIRED, None),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        contract_type=Permanent(),
        roles=frozenset(),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )
    for first, last, amount in (
        (_HIRED, _MONTH_END, pay),
        (date(2026, 7, 20), date(2026, 7, 24), week),
    ):
        result = regular_period(
            year=2026,
            month=7,
            employment=employment,
            events=(SicknessEpisode("s", first, last),),
        )
        assert result.unpaid_absence_deduction == Decimal(amount)
