"""Espero on the school CCNL, Perseo Sirio on the other public CCNLs.

Fondo Scuola Espero, Scheda 'I destinatari e i contributi' (in force from
30/07/2026): worker and employer 1% "dei seguenti elementi retributivi:
retribuzione tabellare, indennità integrativa speciale, tredicesima
mensilità e retribuzione professionale"; the TFR "non [è versato] al Fondo
ma [è accantonato] figurativamente presso l'INPS Gestione ex INPDAP".
Perseo Sirio: 1% + 1% of the retribuzione utile ai fini del TFR.

January 2026, hired that month:

- docente secondaria, 2105.59 (CCNL 2025-2027 Tabella A2: 25,267.04 / 12)
  plus the RPD of 0-14 years, 205.10 (Tabella A3): 2310.69, 23.1069 ->
  23.11 each, solidarity 2.31069 -> 2.31;
- sanita, professionisti, 2076.58, the advance 20.77 and the base assignment
  76.92: 2174.27, 21.7427 -> 21.74 each, solidarity 2.17427 -> 2.17.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
    PublicEndOfService,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.legal_scenario


def _january(slug: str, level: str, fund: str) -> PeriodResult:
    employment = Employment(
        ccnl_id=slug,
        level_code=level,
        seniority=new_hire(),
        pension_fund=PensionFundEnrolment(fund, Decimal("0.01"), tfr_to_fund=True),
        contract_type=Permanent(),
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    return regular_period(employment=employment, current_year=employment_only())


def _entry(result: PeriodResult, account: str) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("slug", "level", "fund", "each", "solidarity"),
    [
        (
            "istruzione-ricerca-aran",
            "DOCENTE_SECONDARIA",
            "ESPERO",
            "23.11",
            "2.31",
        ),
        ("sanita-aran", "PROFESSIONISTI", "PERSEO_SIRIO", "21.74", "2.17"),
    ],
    ids=["istruzione-ricerca-aran-espero", "sanita-aran-perseo_sirio"],
)
def test_one_percent_each_with_the_tfr_notional(
    slug: str, level: str, fund: str, each: str, solidarity: str
) -> None:
    """1% + 1% of the named pay (Espero) or the TFR base, no TFR paid to the fund."""
    result = _january(slug, level, fund)
    assert _entry(result, "pension_fund_employer") == Decimal(each)
    assert _entry(result, "pension_fund_employee") == Decimal(each)
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.inputs["solidarity"] == Decimal(solidarity)
    assert decision.inputs["tfr_to_fund"] == "notional"
    assert _entry(result, "pension_fund_tfr") == 0


@pytest.mark.parametrize(
    ("agreement", "level"),
    [
        pytest.param(
            agreement, level, id=agreement, marks=pytest.mark.census(agreement)
        )
        for agreement, level in (
            ("istruzione-ricerca-aran", "DOCENTE_SECONDARIA"),
            ("afam-aran", "OPERATORE"),
        )
    ],
)
def test_paper_enrolment_costs_the_worker_the_joining_fee(
    agreement: str, level: str
) -> None:
    """EUR 2.58 once on paper, nothing through the site or the salary portal.

    Cost sheet in force from 17 December 2026, p. 1, "Spese di adesione";
    statute art. 7 c. 1 a): through the site of the fund or the salary portal
    "il costo una tantum non verrà addebitato all'associato".
    """
    paper, online = (
        commercio_run(
            ccnl_id=agreement,
            level_code=level,
            month=12,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            pension_fund=PensionFundEnrolment(
                "ESPERO",
                Decimal("0.01"),
                tfr_to_fund=True,
                enrolled_on=date(2026, 12, 17),
                paper_enrolment=on_paper,
            ),
        )
        for on_paper in (True, False)
    )
    for account, fee in (
        ("pension_fund_employee", "2.58"),
        ("pension_fund_employer", "0"),
    ):
        assert _entry(paper, account) - _entry(online, account) == Decimal(fee)


@pytest.mark.parametrize("fund", ["ESPERO", "PERSEO_SIRIO"])
def test_school_and_research_executives_name_their_fund(fund: str) -> None:
    """The dirigenza Istruzione e Ricerca holds both funds."""
    result = _january("dirigenza-istruzione-ricerca-aran", "SECONDA_FASCIA", fund)
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.inputs["fund_code"] == fund
