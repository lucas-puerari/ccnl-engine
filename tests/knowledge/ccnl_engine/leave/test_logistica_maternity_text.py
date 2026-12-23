"""Logistica art. 64, the maternity top-up (p. 90, page image).

C. 1 b): "corrispondere ad ogni fine mese, mediante integrazione [...] di
quanto le lavoratrici percepiscono per atti di previdenza [...], l'intera
retribuzione globale mensile per i primi 5 mesi della sua assenza ed il 50%
di essa per il 6° mese".  The article is in the Sezione prima: it binds the
travelling staff as the rest.  The month counts 30 days: 150 days in full,
30 at half.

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
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.events import InpsSicknessBase, MaternityLeaveEvent
from ccnl_engine.inputs import (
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
    """C. 1 b): 150 days at 100%, 30 at 50%, the sixth month of parental leave."""
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.insured_absence is not None
    rules = work.insured_absence.maternity
    assert rules is not None
    assert (
        rules.integration_rate,
        rules.integration_days,
        rules.next_integration_rate,
        rules.next_integration_days,
        rules.parental_sixth_month,
        rules.net_basis,
    ) == (Decimal(1), 150, Decimal("0.5"), 30, True, True)
    assert rules.normal_pay_indemnity is True


def _march(
    ccnl: str, level: str, stated: InpsSicknessBase | None = None
) -> dict[str, Decimal]:
    leave = MaternityLeaveEvent(
        date(2026, 1, 1), date(2026, 5, 31), maternity_base_pay=stated
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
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
