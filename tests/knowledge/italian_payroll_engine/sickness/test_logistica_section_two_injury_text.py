"""Logistica, section two (ex magazzini generali), art. 77 c. 8 (p. 95).

"Nel caso di infortunio sul lavoro, l'azienda integrerà per tutti i
lavoratori il trattamento erogato dall'istituto assicuratore fino al cento
per cento della retribuzione netta di fatto, dal primo giorno fino alla
guarigione clinica."

Level 3, injured from 9 January 2026 to the end of the year.  In March
(days 51-81) section one tops up to the gross pay of art. 63 and section two
to the net pay, less.  Section one stops after 3 + 5 months at most.  INAIL
at 75%, the twelfths of the 13th and 14th included, is 65.91 a day, 72.82 with
the 9.49% of the worker: more than a day of pay over a whole month.  From 1 to
4 December, four working days of 74.88, section two still adds the difference.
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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("logistica-trasporto-confetra")

_HIRED = date(2025, 1, 1)


def _top_up(month: int, *, legacy: bool, last: date = date(2026, 12, 31)) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                roles=frozenset(),
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=legacy
            ),
            facts=PeriodFacts(events=(WorkInjuryEvent(date(2026, 1, 9), last),)),
        )
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_intg")),
        Decimal(0),
    )


def test_section_two_tops_up_to_the_net_pay() -> None:
    """March: section two tops up less than section one, to the net."""
    one, two = _top_up(3, legacy=False), _top_up(3, legacy=True)
    assert one > two > 0


def test_section_two_tops_up_until_recovery() -> None:
    """To 4 December section one has stopped, section two still pays."""
    end = date(2026, 12, 4)
    assert _top_up(12, legacy=False, last=end) == 0
    assert _top_up(12, legacy=True, last=end) == Decimal("8.25")
