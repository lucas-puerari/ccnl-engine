"""Logistica art. 64, the maternity top-up (p. 90, page image).

C. 1 b): "corrispondere ad ogni fine mese, mediante integrazione [...] di
quanto le lavoratrici percepiscono per atti di previdenza [...], l'intera
retribuzione globale mensile per i primi 5 mesi della sua assenza ed il 50%
di essa per il 6° mese".  The article is in the Sezione prima: it binds the
travelling staff as the rest.  Five months of the
calendar in full, the sixth at half.

The top-up follows "gli stessi criteri previsti dal precedente art.63", A c.
14: only the part of the indemnity for the minimum and the scatti (not the
EPA, nor the ratei of the 13th and 14th in the INPS daily base) is set against
it, "aumentata figurativamente dell'incidenza contributiva a carico del
dipendente", 9.49%.  A leave from 1 January 2026, hired on 1 January 2024 with
one scatto; March, 31 days at 80%:

- staff, level 3: minimum 1916.84, scatto 24.27, EPA 30, monthly 1971.11.
  INPS: 1971.11 / 30 * 14 / 12 * 31 * 80% = 1901.03.  Counted: 1941.11 / 30 *
  31 * 80% = 1604.65, over 0.9051 = 1772.90.  Top-up 1971.11 - 1772.90 =
  198.21 (70.08 before, on the whole indemnity).
- travelling, level C3: minimum 1971.61, scatto 24.79, EPA 50, monthly
  2046.40.  INPS 1973.64.  Counted 1650.36, over 0.9051 = 1823.40.  Top-up
  223.00 (72.76 before).

A leave from 1 July to 10 December: the five months end on 30 November, so
November is topped up whole.  Level 3: 1971.11 - 1941.11 * 80% / 0.9051 =
255.40; C3: 2046.40 - 1996.40 * 80% / 0.9051 = 281.82.  On 150 days it ended
on 27 November: 229.86 and 253.64.

The sixth month, parental leave at 30% after a maternity leave to 30 June, a
day of July: level 3, 1971.11 / 60 - 1941.11 / 30 * 30% / 0.9051 = 11.4054, 31
of them 353.57; C3, 34.1067 - 22.0573 = 12.0493, 373.53.  After a leave to 31
January the month is February: March has none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_HIRED = date(2024, 1, 1)


@pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
def test_five_months_in_full_and_half_the_sixth(ccnl: str) -> None:
    """C. 1 b): five months at 100%, the sixth at 50%, parental leave too."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.insured_absence is not None
    rules = work.insured_absence.maternity
    assert rules is not None
    assert (
        rules.integration_rate,
        rules.integration_months,
        rules.next_integration_rate,
        rules.next_integration_months,
        rules.parental_sixth_month,
        rules.net_basis,
    ) == (Decimal(1), 5, Decimal("0.5"), 1, True, True)
    assert rules.normal_pay_indemnity is True


def _march(
    ccnl: str, level: str, stated: InpsSicknessBase | None = None
) -> dict[str, Decimal]:
    leave = MaternityLeaveEvent(
        date(2026, 1, 1), date(2026, 5, 31), maternity_base_pay=stated
    )
    return _month(ccnl, level, 3, leave)


def _month(
    ccnl: str, level: str, month: int, leave: MaternityLeaveEvent | ParentalLeaveEvent
) -> dict[str, Decimal]:
    """Return the items of a month of 2026 with ``leave``.

    Returns:
        The amounts by the end of the item id.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                roles=frozenset(),
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(leave,)),
        )
    )
    return {i.item_id.rsplit("_", 1)[1]: i.amount for i in result.pay_items}


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_staff_top_up_counts_the_indemnity_of_the_normal_pay() -> None:
    """March 2026, level 3: 1971.11 - 1604.65 / 0.9051 = 198.21."""
    items = _march(_STAFF, "3")

    assert (items["inps"], items["intg"]) == (Decimal("1901.03"), Decimal("198.21"))


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_travelling_top_up_counts_the_indemnity_of_the_normal_pay() -> None:
    """March 2026, level C3: 2046.40 - 1650.36 / 0.9051 = 223.00."""
    items = _march(_TRAVEL, "C3")

    assert (items["inps"], items["intg"]) == (Decimal("1973.64"), Decimal("223.00"))


def test_the_pay_stated_for_the_month_before_is_the_one_counted() -> None:
    """Level C3, December paid 1900 over 25 days, an operaia.

    INPS (1900 + 1900 / 6) / 25 * 31 * 80% = 2198.93.  Counted 1900 * 1996.40 /
    2046.40 / 25 * 31 * 80% = 1838.75, over 0.9051 = 2031.54: top-up 14.86.
    """
    items = _march(
        _TRAVEL, "C3", InpsSicknessBase(Decimal(1900), Decimal(0), paid_days=25)
    )

    assert (items["inps"], items["intg"]) == (Decimal("2198.93"), Decimal("14.86"))


@pytest.mark.parametrize(
    ("ccnl", "level", "november", "july"),
    [(_STAFF, "3", "255.40", "353.57"), (_TRAVEL, "C3", "281.82", "373.53")],
    ids=[_STAFF, _TRAVEL],
)
def test_the_months_are_those_of_the_calendar(
    ccnl: str, level: str, november: str, july: str
) -> None:
    """The fifth month ends on 30 November; the sixth has 31 days, or 28."""
    fifth = MaternityLeaveEvent(date(2026, 7, 1), date(2026, 12, 10))
    assert _month(ccnl, level, 11, fifth)["intg"] == Decimal(november)
    assert "intg" not in _month(ccnl, level, 12, fifth)

    def parental(month: int, birth: date, ended: date) -> dict[str, Decimal]:
        days = date(2026, month, 1), date(2026, month, 31)
        leave = ParentalLeaveEvent(*days, birth, ParentalLeaveTaken(0, 90, 0), ended)
        return _month(ccnl, level, month, leave)

    sixth = parental(7, date(2026, 3, 30), date(2026, 6, 30))
    assert sixth["intg"] == Decimal(july)
    assert "intg" not in parental(3, date(2025, 10, 31), date(2026, 1, 31))
