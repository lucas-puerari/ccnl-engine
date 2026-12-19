"""Logistica art. 64, the maternity top-up (p. 90, page image).

C. 1 b): "corrispondere ad ogni fine mese, mediante integrazione [...] di
quanto le lavoratrici percepiscono per atti di previdenza [...], l'intera
retribuzione globale mensile per i primi 5 mesi della sua assenza ed il 50%
di essa per il 6° mese".  The article is in the Sezione prima: it binds the
travelling staff as the rest.  The month counts 30 days: 150 days in full,
30 at half.

A leave from 1 January 2026: in March INPS and the top-up make the whole
monthly pay (minimo, EPA and scatti).  The top-up follows the criteria of art.
63 A c. 14 ("unicamente la parte di indennità afferente la normale
retribuzione globale mensile", grossed up): the engine subtracts the whole
indemnity, so the census rows stay unverified.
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
from ccnl_engine.events import MaternityLeaveEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize(
    ("ccnl", "level"), [(_STAFF, "3"), (_TRAVEL, "C3")], ids=[_STAFF, _TRAVEL]
)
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
    ) == (Decimal(1), 150, Decimal("0.5"), 30, True, False)


@_BOTH
def test_inps_and_the_top_up_make_the_monthly_pay(ccnl: str, level: str) -> None:
    """March 2026, days 59-89 of the leave: the whole retribuzione globale."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(MaternityLeaveEvent(date(2026, 1, 1), date(2026, 5, 31)),)
            ),
        )
    )
    items = {i.item_id.rsplit("_", 1)[1]: i.amount for i in result.pay_items}
    pay = sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.startswith(("base_salary_", "seniority_", "allowance_EPA_"))
        ),
        Decimal(0),
    )

    assert items["intg"] > 0
    assert items["inps"] + items["intg"] == pay
