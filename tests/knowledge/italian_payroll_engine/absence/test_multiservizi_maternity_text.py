"""Multiservizi art. 52, the maternity (PDF e4be4aff27e6, p. 69).

"Per le lavoratrici con mansioni impiegatizie si applica, qualora più favorevole
rispetto a quanto previsto dalla legge, il seguente trattamento: corresponsione
della retribuzione intera per i primi 4 mesi di assenza e di quanto previsto dalla
normativa di legge di cui al precedente comma nel mese successivo, fatta deduzione
di quanto le lavoratrici percepiscono a titolo di indennità".

The renewals of 2021 and 2025 leave it unchanged, for ANIP and for the
cooperatives alike.  INPS pays 80% of the daily pay,
a 30th of the month and of the ratei of the 13th and 14th, each calendar day.
Leave from 1 February 2026: the four months end on 31 May.
"""

from __future__ import annotations

from datetime import date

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
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)


def _leave(
    level: str,
    category: WorkerCategory | None,
    until: date,
    ccnl_id: str = "multiservizi-anip",
) -> tuple[str, str, bool]:
    """Pay the month of ``until``, in a leave from 1 February 2026.

    Returns:
        The INPS indemnity, the top-up and whether the category is asked.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(until.year, until.month),
            payment_date=until,
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2024, 1, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(MaternityLeaveEvent(date(2026, 2, 1), until),)),
        )
    )
    decision = next(d for d in result.decisions if d.capability == "maternity_leave")
    return (
        str(decision.inputs["indemnity"]),
        str(decision.inputs["integration"]),
        any(i.code == "maternity_category_unknown" for i in result.issues),
    )


@pytest.mark.census("multiservizi-anip")
def test_the_impiegate_have_four_months_of_whole_pay() -> None:
    """1,442.86 x 14 / 12 / 30 x 80% x 31 = 1,391.56; March 51.30, May the same.

    June, the fifth month: INPS alone, 1,346.67.
    """
    impiegata = WorkerCategory.IMPIEGATO
    whole = ("1391.56", "51.30", False)
    assert _leave("4", impiegata, date(2026, 3, 31)) == whole
    assert _leave("4", impiegata, date(2026, 5, 31)) == whole
    assert _leave("4", impiegata, date(2026, 6, 30)) == ("1346.67", "0", False)


@pytest.mark.census("multiservizi-anip")
def test_the_operaie_have_the_indemnity_of_the_law() -> None:
    """1,303.50 x 14 / 12 / 30 x 80% x 31 = 1,257.15, 46.35 below the pay."""
    march = _leave("2", WorkerCategory.OPERAIO, date(2026, 3, 31))
    assert march == ("1257.15", "0", False)


@pytest.mark.census("multiservizi-cooperative-confapi")
def test_the_impiegate_of_the_cooperatives_have_the_same_months() -> None:
    """1,489.83 x 14 / 12 / 30 x 80% x 31 = 1,436.86; March 52.97, June 0.

    The operaie have the law alone, 47.77 below the pay of 1,343.50.
    """
    ccnl_id = "multiservizi-cooperative-confapi"
    impiegata, operaia = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
    march, june = date(2026, 3, 31), date(2026, 6, 30)
    assert _leave("4", impiegata, march, ccnl_id) == ("1436.86", "52.97", False)
    assert _leave("4", impiegata, june, ccnl_id) == ("1428.87", "0", False)
    assert _leave("2", operaia, march, ccnl_id) == ("1295.73", "0", False)


def test_a_category_not_stated_is_asked() -> None:
    """The run pays the law meanwhile."""
    assert _leave("4", None, date(2026, 3, 31)) == ("1391.56", "0", True)
